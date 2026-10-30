import { type ReactNode, useEffect, useRef } from "react";

interface Props {
  open: boolean;
  title: ReactNode;
  onClose: () => void;
  wide?: boolean;
  /** No padding: the content (e.g. a table with a sticky header) fills the body. */
  flush?: boolean;
  children: ReactNode;
}

/** Native modal dialog: traps focus, closes on Esc or a click on the backdrop. */
export function Dialog({ open, title, onClose, wide, flush, children }: Props) {
  const ref = useRef<HTMLDialogElement>(null);

  useEffect(() => {
    const dialog = ref.current;
    if (!dialog) return;
    if (open && !dialog.open) dialog.showModal();
    if (!open && dialog.open) dialog.close();
  }, [open]);

  return (
    <dialog
      ref={ref}
      className={wide ? "dialog wide" : "dialog"}
      onClose={onClose}
      onClick={(e) => {
        if (e.target === ref.current) onClose(); // backdrop
      }}
      onKeyDown={(e) => {
        if (e.key === "Escape") onClose();
      }}
    >
      <header className="dialog-head">
        <h2>{title}</h2>
        <button type="button" className="icon-button" aria-label="Close" onClick={onClose}>
          ×
        </button>
      </header>
      <div className={flush ? "dialog-body flush" : "dialog-body"}>{children}</div>
    </dialog>
  );
}
