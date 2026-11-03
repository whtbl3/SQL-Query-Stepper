import { describe, expect, it } from "vitest";
import {
  STATIONS,
  TOPICS,
  type Topic,
  continueTarget,
  courseCounts,
  firstOpenPart,
  hasPractice,
  leadsTo,
  missingPrerequisites,
  topicById,
  topicState,
} from "./curriculum";
import type { Lesson } from "./lesson";
import { LESSONS } from "./lesson";
import { emptyProgress, markDone, visit } from "./progress";

function must(id: string): Topic {
  const topic = topicById(id);
  if (!topic) throw new Error(`no topic ${id}`);
  return topic;
}

const lesson = (topic: string, parts: number): Lesson => ({
  topic,
  parts: Array.from({ length: parts }, (_, i) => ({
    kind: "theory" as const,
    title: `part ${i}`,
    blocks: [],
  })),
});

const lessons = {
  "select-columns": lesson("select-columns", 2),
  "where-null": lesson("where-null", 3),
};

describe("the curriculum", () => {
  it("has unique topics whose prerequisites exist", () => {
    const ids = TOPICS.map((t) => t.id);
    expect(new Set(ids).size).toBe(ids.length);
    for (const topic of TOPICS) {
      for (const p of topic.prerequisites) expect(ids).toContain(p);
    }
  });

  it("puts every SELECT topic on a station and Advanced beyond SELECT", () => {
    for (const topic of TOPICS) {
      if (topic.course === "advanced") expect(topic.station).toBe("beyond");
      else expect(STATIONS).toContain(topic.station);
    }
  });

  it("has no practice beyond SELECT", () => {
    expect(hasPractice(must("transactions"))).toBe(false);
    expect(hasPractice(must("joins"))).toBe(true);
  });

  it("knows what a topic leads to", () => {
    expect(leadsTo("group-by").map((t) => t.id)).toEqual(["having", "window-functions"]);
  });

  it("every lesson file belongs to a topic", () => {
    for (const id of Object.keys(LESSONS)) expect(topicById(id)).toBeDefined();
  });
});

describe("topic states", () => {
  const where = must("where-null");

  it("goes from no content to not started, in progress and learned", () => {
    expect(topicState(must("joins"), lessons, emptyProgress())).toBe("no-content");
    expect(topicState(where, lessons, emptyProgress())).toBe("not-started");
    expect(topicState(where, lessons, visit(emptyProgress(), "where-null", 0))).toBe("in-progress");
    let p = markDone(emptyProgress(), "where-null", 0);
    expect(topicState(where, lessons, p)).toBe("in-progress");
    p = markDone(markDone(p, "where-null", 1), "where-null", 2);
    expect(topicState(where, lessons, p)).toBe("learned");
  });

  it("names unlearned prerequisites without locking", () => {
    expect(missingPrerequisites(where, lessons, emptyProgress()).map((t) => t.id)).toEqual([
      "select-columns",
    ]);
    const p = markDone(markDone(emptyProgress(), "select-columns", 0), "select-columns", 1);
    expect(missingPrerequisites(where, lessons, p)).toEqual([]);
  });

  it("opens a lesson at its first part not done", () => {
    expect(firstOpenPart(lessons["where-null"], [0, 2])).toBe(1);
    expect(firstOpenPart(lessons["where-null"], [0, 1, 2])).toBe(0);
  });
});

describe("continue and counts", () => {
  it("continues at the part opened last until its topic is learned", () => {
    expect(continueTarget(lessons, emptyProgress())).toBeNull();
    let p = visit(emptyProgress(), "where-null", 2);
    expect(continueTarget(lessons, p)).toEqual({ topic: "where-null", part: 2 });
    for (const i of [0, 1, 2]) p = markDone(p, "where-null", i);
    expect(continueTarget(lessons, p)).toBeNull();
  });

  it("ignores a last part that no longer exists", () => {
    expect(continueTarget(lessons, visit(emptyProgress(), "where-null", 9))).toEqual({
      topic: "where-null",
      part: 0,
    });
    expect(continueTarget(lessons, visit(emptyProgress(), "gone", 0))).toBeNull();
  });

  it("counts a course's topics, those with content, and those learned", () => {
    const p = markDone(markDone(emptyProgress(), "select-columns", 0), "select-columns", 1);
    expect(courseCounts("basic", lessons, p)).toEqual({ topics: 7, withContent: 2, learned: 1 });
  });
});
