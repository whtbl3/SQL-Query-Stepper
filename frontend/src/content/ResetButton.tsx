/** Back to the starting code (2026-11-27), as LeetCode's reset: an icon in the editor's tool
 *  bar, off while the code is the starter, and a question first, so a slip loses nothing. */
export function ResetButton({
  code,
  starter,
  onReset,
}: {
  code: string;
  starter: string;
  onReset: (starter: string) => void;
}) {
  const changed = code.trim() !== starter.trim();
  return (
    <button
      type="button"
      className="editor-tool-button reset-code"
      title="Reset to the starting code"
      aria-label="Reset to the starting code"
      disabled={!changed}
      onClick={() => {
        if (window.confirm("Reset the editor to the starting code? Your current code is lost.")) {
          onReset(starter);
        }
      }}
    >
      <svg viewBox="0 0 16 16" aria-hidden="true">
        <path d="M3 3v3.5h3.5" />
        <path d="M3.4 6.3A5 5 0 1 1 3 9" />
      </svg>
    </button>
  );
}
