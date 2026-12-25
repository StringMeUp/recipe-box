import { useEffect, useState } from 'react'
import { CloseIcon, SearchIcon } from './Icons.jsx'

const SEARCH_DELAY_MS = 300

// The search box. It searches by itself 300 ms after the last key, at once on
// Enter, and the ✕ empties it at once. q is the search in the address;
// onSearch(text) puts a new one there.
//
// In Compose terms: `text` is the TextField's state, and the effect below is a
// LaunchedEffect(text) that delay(300)s before telling the ViewModel. Typing
// again within 300 ms cancels the waiting one, like a restarted LaunchedEffect.
function SearchBox({ q, onSearch, large = false }) {
  const [text, setText] = useState(q)

  // When q changes from outside (the back button, "Clear filters"), the box
  // follows. This runs during rendering, React's way to adjust state when a
  // prop changes. When the change came from our own typing, the text already
  // matches q and stays as it is, spaces included.
  const [seenQ, setSeenQ] = useState(q)
  if (q !== seenQ) {
    setSeenQ(q)
    if (text.trim() !== q) setText(q)
  }

  useEffect(() => {
    const next = text.trim()
    if (next === q) return
    const timer = setTimeout(() => onSearch(next), SEARCH_DELAY_MS)
    // Cleanup: a new key, or leaving the page, cancels the waiting search.
    return () => clearTimeout(timer)
  }, [text, q, onSearch])

  function handleSubmit(event) {
    event.preventDefault()
    onSearch(text.trim())
  }

  function clear() {
    setText('')
    onSearch('')
  }

  return (
    <form onSubmit={handleSubmit} role="search" className="relative w-full">
      <SearchIcon
        className={`pointer-events-none absolute top-1/2 left-4 -translate-y-1/2 text-stone-400 ${large ? 'h-6 w-6' : 'h-5 w-5'}`}
      />
      <input
        name="q"
        type="search"
        value={text}
        onChange={(event) => setText(event.target.value)}
        aria-label="Search recipes"
        placeholder="Search dishes or ingredients"
        className={`input rounded-full pr-12 ${large ? 'py-4 pl-13 text-lg' : 'pl-12'}`}
      />
      {text && (
        <button
          type="button"
          onClick={clear}
          aria-label="Clear search"
          className="absolute top-1/2 right-3 -translate-y-1/2 rounded-full p-1.5 text-stone-500 hover:bg-stone-100 hover:text-stone-800"
        >
          <CloseIcon className="h-5 w-5" />
        </button>
      )}
    </form>
  )
}

export default SearchBox
