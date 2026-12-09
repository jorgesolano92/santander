import { useEffect, useState } from "react";

/**
 * Versión del software del puesto (health). Visible en la barra superior.
 */
export function PanelSoftwareVersion({ apiFetch }) {
  const [label, setLabel] = useState(null);
  const [title, setTitle] = useState("");

  useEffect(() => {
    let cancelled = false;
    const load = async () => {
      try {
        const data = await apiFetch("/api/health");
        if (cancelled || !data) return;
        const next =
          data.label ||
          (data.version
            ? `v${data.version}${data.git_sha ? ` · ${data.git_sha}` : ""}`
            : null);
        setLabel(next);
        const parts = [
          next && `Software ${next}`,
          data.updated_at && `Actualizado: ${data.updated_at}`,
        ].filter(Boolean);
        setTitle(parts.join("\n"));
      } catch {
        /* ignore */
      }
    };
    void load();
    const iv = setInterval(() => void load(), 120000);
    return () => {
      cancelled = true;
      clearInterval(iv);
    };
  }, [apiFetch]);

  if (!label) return null;

  return (
    <span
      title={title || label}
      style={{
        fontSize: 11,
        fontWeight: 600,
        letterSpacing: 0.2,
        opacity: 0.92,
        whiteSpace: "nowrap",
        padding: "3px 8px",
        borderRadius: 6,
        background: "rgba(255,255,255,0.14)",
        border: "1px solid rgba(255,255,255,0.22)",
        fontFamily: "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace",
      }}
    >
      {label}
    </span>
  );
}
