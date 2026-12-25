// Helpers for the Ask page (8.4): the answer text and the title of its recipe list.

// The answer as pieces of text and links. Claude sometimes writes **bold**, and
// there's no Markdown renderer, so ** and __ are removed. Each [n] becomes a link
// to the n-th source; a number without a source stays plain text.
export function answerParts(answer, sources) {
  const text = answer.replaceAll('**', '').replaceAll('__', '')
  return text.split(/(\[\d+\])/).map((piece) => {
    const n = Number(piece.match(/^\[(\d+)\]$/)?.[1])
    const recipe = n >= 1 ? sources[n - 1] : undefined
    return recipe ? { n, id: recipe.id } : { text: piece }
  })
}

// What the list under the answer is called. The API has no "no match" flag, so the
// citations decide: an answer citing a recipe has sources; one citing none (such as
// "I found no matching recipe") only shows the closest recipes the search found.
export function listTitle(answer, sources) {
  if (answer === null) return 'Recipes matching your words'
  const cites = answerParts(answer, sources).some((part) => part.id !== undefined)
  return cites ? 'Sources' : 'Closest recipes'
}
