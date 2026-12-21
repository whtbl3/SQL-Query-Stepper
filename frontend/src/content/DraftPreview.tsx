import { useEffect, useState } from "react";
import { LoadingScreen } from "../LoadingScreen";
import { UnitPage } from "../learn/UnitPage";
import type { StepId } from "../learn/curriculum";
import { emptyProgress } from "../learn/progress";
import type { FileLesson } from "./contract";

type PreviewPayload = {
  lesson: FileLesson;
  chapter: { id: string; title: string } | null;
  next: Pick<FileLesson, "id" | "title" | "status" | "replaces_legacy_id"> | null;
  previous: Pick<FileLesson, "id" | "title" | "status" | "replaces_legacy_id"> | null;
};

/** Load draft data, then use the ordinary lesson page with progress writes disabled. */
export function DraftPreview({
  lessonId,
  routeStep = null,
}: { lessonId: string; routeStep?: StepId | null }) {
  const [payload, setPayload] = useState<PreviewPayload | null>(null);
  const [error, setError] = useState("");
  useEffect(() => {
    const controller = new AbortController();
    setPayload(null);
    setError("");
    fetch(`/__chalkline/draft-preview?id=${encodeURIComponent(lessonId)}`, {
      signal: controller.signal,
      cache: "no-store",
    })
      .then((response) => {
        if (!response.ok) throw new Error("Lesson draft not found.");
        return response.json() as Promise<PreviewPayload>;
      })
      .then(setPayload)
      .catch((caught) => {
        if (!controller.signal.aborted) setError(String(caught));
      });
    return () => controller.abort();
  }, [lessonId]);
  if (error)
    return (
      <main className="ui page" role="alert">
        {error}
      </main>
    );
  if (!payload) return <LoadingScreen />;
  return (
    <UnitPage
      unitId={payload.lesson.replaces_legacy_id ?? payload.lesson.id}
      routeStep={routeStep}
      previewLesson={payload.lesson}
      previewNext={payload.next}
      previewPrevious={payload.previous}
      previewChapterTitle={payload.chapter?.title}
      progress={emptyProgress()}
      update={() => {}}
    />
  );
}
