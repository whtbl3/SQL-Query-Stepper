import { Stepper } from "./App";
import { useRoute } from "./learn/router";

/** The screens by route (spec 040): the knowledge map, a lesson, or the Stepper alone. */
export function Shell() {
  const route = useRoute();
  if (route.name === "sandbox") return <Stepper />;
  return <Stepper />;
}
