export function safeUrl(value) {
  try {
    const url = new URL(value)
    if (
      ['https:', 'http:'].includes(url.protocol) &&
      !url.username &&
      !url.password
    )
      return url
  } catch {
    /* Render invalid URLs as text. */
  }
}

// Only transform plain Markdown text, leaving links and code untouched.
export function references(sources) {
  const refs = new Set(sources.map((c) => String(c.reference)))
  return (tree) => {
    function visit(node) {
      if (!node.children || ['link', 'linkReference'].includes(node.type))
        return
      node.children = node.children.flatMap((child) => {
        if (child.type !== 'text') {
          visit(child)
          return [child]
        }
        return child.value.split(/(\[\d+\])/).map((value) => {
          const ref = value.slice(1, -1)
          const text = { type: 'text', value }
          return /^\[\d+\]$/.test(value) && refs.has(ref)
            ? { type: 'link', url: '#source-' + ref, children: [text] }
            : text
        })
      })
    }
    visit(tree)
  }
}
