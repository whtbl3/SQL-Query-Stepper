import { afterEach, describe, expect, it, vi } from "vitest";
import { serverGrading } from "./adapters";

afterEach(() => vi.unstubAllGlobals());

describe("server-backed Content System quiz grading", () => {
  const submission = {
    lessonId: "sql-basic-database-la-gi",
    activityId: "sql-basic-db-quiz-dbms",
    optionIds: ["manager"],
    preview: true,
  };

  it("sends stable IDs and receives only status and explanation", async () => {
    const fetcher = vi.fn(async (_url: string, _init: RequestInit) => ({
      ok: true,
      json: async () => ({
        status: "correct",
        message: "PostgreSQL là DBMS.",
      }),
    }));
    vi.stubGlobal("fetch", fetcher);
    expect(await serverGrading.validateSubmission(submission)).toEqual({
      status: "correct",
      message: "PostgreSQL là DBMS.",
    });
    expect(fetcher).toHaveBeenCalledWith(
      "/api/content/quiz/grade",
      expect.objectContaining({
        method: "POST",
        credentials: "same-origin",
      }),
    );
    const body = JSON.parse(String(fetcher.mock.calls[0]?.[1].body));
    expect(body).toEqual({
      lesson_id: submission.lessonId,
      quiz_id: submission.activityId,
      option_ids: ["manager"],
      preview: true,
      // The lesson's language (spec 060): Vietnamese where no browser says otherwise.
      lang: "vi",
    });
    expect(body).not.toHaveProperty("correct_option_ids");
  });

  it("rejects invalid responses and server errors", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async () => ({
        ok: true,
        json: async () => ({
          status: "incorrect",
          message: "Khóa ngoại không bắt buộc duy nhất.",
        }),
      })),
    );
    expect(await serverGrading.validateSubmission(submission)).toEqual({
      status: "incorrect",
      message: "Khóa ngoại không bắt buộc duy nhất.",
    });
    vi.stubGlobal(
      "fetch",
      vi.fn(async () => ({
        ok: true,
        json: async () => ({ status: "unavailable", message: "?" }),
      })),
    );
    await expect(serverGrading.validateSubmission(submission)).rejects.toThrow("not valid");
    vi.stubGlobal(
      "fetch",
      vi.fn(async () => ({
        ok: false,
        json: async () => ({ error: { message: "Quiz không hợp lệ" } }),
      })),
    );
    await expect(serverGrading.validateSubmission(submission)).rejects.toThrow("Quiz không hợp lệ");
    await expect(
      serverGrading.validateSubmission({ ...submission, optionIds: [] }),
    ).rejects.toThrow("Pick an answer");
  });
});
