interface Props {
  file: File | null;
}

export function DocumentViewer({ file }: Props) {
  if (!file) {
    return (
      <div
        className="flex items-center justify-center h-full rounded text-sm"
        style={{
          background: "var(--ks-raised)",
          color: "var(--ks-faint)",
          border: "1px solid var(--ks-rule)",
        }}
      >
        Source document will appear here
      </div>
    );
  }
  const url = URL.createObjectURL(file);
  return (
    <iframe
      src={url}
      className="w-full h-full rounded"
      style={{ border: "1px solid var(--ks-rule)" }}
      title="Source document"
    />
  );
}
