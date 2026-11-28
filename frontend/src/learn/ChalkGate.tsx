import { useState } from "react";
import { googleSignInHref } from "../api";
import { ChalkIcon, useRewards } from "./Dashboard";
import { ChalkRefused, isOpen, unlock } from "./rewards";

/** What an interview keeps back behind chalk (spec 065): its answer or its hidden tests. Open
 *  (solved, unlocked, or a free account): one plain button. Otherwise the price, asked once
 *  more before it is spent, or the way to sign in. */
export function ChalkGate({
  item,
  what,
  label,
  busy = false,
  onOpen,
}: {
  item: string;
  what: "hidden" | "solution";
  label: string;
  busy?: boolean;
  onOpen: () => void;
}) {
  const rewards = useRewards();
  const [asking, setAsking] = useState(false);
  const [spending, setSpending] = useState(false);
  const [refused, setRefused] = useState("");
  const thing = what === "solution" ? "the answer" : "the hidden tests";
  if (rewards === undefined)
    return (
      <button type="button" className="btn btn-quiet btn-small" disabled>
        {label}
      </button>
    );
  if (isOpen(rewards, item, what))
    return (
      <button type="button" className="btn btn-quiet btn-small" disabled={busy} onClick={onOpen}>
        {label}
      </button>
    );
  // A Data Engineer track question's answer is cheaper than a problem's (spec 066).
  const question = item.startsWith("de-") && !item.startsWith("de-stream-") && what === "solution";
  const cost =
    (question ? rewards?.prices.question : rewards?.prices[what]) ??
    (question ? 2 : what === "solution" ? 5 : 3);
  if (!rewards?.personal)
    return (
      <p className="chalk-gate meta">
        <a href={googleSignInHref(`${location.pathname}${location.hash}`)}>Sign in with Google</a>{" "}
        to open {thing} with <ChalkIcon size={14} /> {cost} chalk.
      </p>
    );
  const balance = rewards.balance;
  if (balance < cost)
    return (
      <p className="chalk-gate meta">
        {label} costs <ChalkIcon size={14} /> {cost} chalk; you have {balance}. Solve a problem to
        earn more, or solve this one to open it for free.
      </p>
    );
  if (!asking)
    return (
      <button
        type="button"
        className="btn btn-quiet btn-small chalk-gate-button"
        onClick={() => setAsking(true)}
      >
        {label} · <ChalkIcon size={14} /> {cost}
      </button>
    );
  return (
    <fieldset className="chalk-gate chalk-gate-ask">
      <legend className="visually-hidden">Unlock {thing}</legend>
      <span>
        Spend <ChalkIcon size={14} /> {cost} of your {balance} chalk on {thing}?
      </span>
      <button
        type="button"
        className="btn btn-primary btn-small"
        disabled={spending}
        onClick={async () => {
          setSpending(true);
          setRefused("");
          try {
            await unlock(item, what);
            setAsking(false);
            onOpen();
          } catch (error) {
            setRefused(error instanceof ChalkRefused ? error.message : "The unlock failed.");
          } finally {
            setSpending(false);
          }
        }}
      >
        {spending ? "Unlocking…" : "Unlock"}
      </button>
      <button type="button" className="btn btn-quiet btn-small" onClick={() => setAsking(false)}>
        Cancel
      </button>
      {refused && <p className="meta">{refused}</p>}
    </fieldset>
  );
}
