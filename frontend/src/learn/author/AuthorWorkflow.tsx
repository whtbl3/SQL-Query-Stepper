import { PageActions } from "../PageActions";

export function AuthorToolbar({
  openTemplate,
  saveDraft,
  check,
  publish,
}: {
  openTemplate?: () => void;
  saveDraft?: () => void;
  check?: () => void;
  publish?: () => void;
}) {
  return (
    <div className="studio-toolbar studio-panehead">
      <PageActions placement="toolbar" />
      <div className="studio-tools">
        <button
          className="btn btn-small"
          type="button"
          disabled={!openTemplate}
          onClick={openTemplate}
        >
          Mở đề mẫu
        </button>
        <button className="btn btn-small" type="button" disabled={!saveDraft} onClick={saveDraft}>
          Lưu nháp
        </button>
        <button className="btn btn-small" type="button" disabled={!check} onClick={check}>
          Kiểm tra
        </button>
        <button
          className="btn btn-primary btn-small"
          type="button"
          disabled={!publish}
          onClick={publish}
        >
          Xuất bản
        </button>
      </div>
    </div>
  );
}

export function AuthorSteps({ checking, checked }: { checking: boolean; checked: boolean }) {
  const active = checking ? 1 : checked ? 2 : 0;
  return (
    <ol className="studio-steps" aria-label="Các bước tạo đề">
      {["Soạn đề", "Kiểm tra", "Xuất bản"].map((label, index) => (
        <li key={label} aria-current={index === active ? "step" : undefined}>
          <span aria-hidden="true">{index + 1}</span>
          {label}
        </li>
      ))}
    </ol>
  );
}
