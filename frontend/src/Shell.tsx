import "@fontsource/chivo-mono/400.css";
import "@fontsource/chivo-mono/500.css";
import "@fontsource/chivo-mono/800.css";
import "./learn/learn.css";
import { useEffect } from "react";
import { Stepper } from "./App";
import { KnowledgeMap } from "./learn/KnowledgeMap";
import { LearnBar } from "./learn/LearnBar";
import { LessonPage } from "./learn/LessonPage";
import { useProgress } from "./learn/progress";
import { useRoute } from "./learn/router";

/** The screens by route (spec 040): the knowledge map, a lesson, or the Stepper alone. */
export function Shell() {
  const route = useRoute();
  const [progress, update] = useProgress();

  useEffect(() => {
    document.title =
      route.name === "sandbox" ? "SQL Query Stepper" : "SQL Stepper: learn SQL step by step";
  }, [route.name]);

  if (route.name === "sandbox") return <Stepper />;
  return (
    <div className="learn">
      <LearnBar route={route} progress={progress} />
      {route.name === "map" ? (
        <KnowledgeMap selected={route.topic} progress={progress} />
      ) : (
        <LessonPage
          key={route.topic}
          topicId={route.topic}
          part={route.part}
          progress={progress}
          update={update}
        />
      )}
    </div>
  );
}
