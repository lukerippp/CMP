export function DisclaimerFooter() {
  return (
    <footer
      className="w-full px-6 py-3 text-center text-xs border-t shrink-0"
      style={{
        background: "var(--ks-lacquer-deep)",
        borderColor: "var(--ks-rule)",
        color: "var(--ks-muted)",
      }}
    >
      This is a summary tool, not advice. Verify all figures and details
      against the original document.
    </footer>
  );
}
