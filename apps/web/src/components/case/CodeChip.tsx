/** A code shown next to its plain meaning, with a tooltip that says what kind of code it is (SPEC-014). */
export function CodeChip({ code, title }: { code: string; title: string }) {
  return (
    <abbr title={title} className="ml-1.5 cursor-help rounded bg-st-gray-bg px-1.5 py-px font-mono text-[11px] text-neutral-600 no-underline">
      {code}
    </abbr>
  )
}
