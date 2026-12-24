import { useEffect, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import RecipeCard from './RecipeCard.jsx'
import { getRecipes, getTags } from '../services/api.js'

const PAGE_SIZE = 12

// The list behind the home page, "My recipes" and "My favorites": tag buttons,
// search, grid and "Load more". mine and favorites narrow it for the logged-in
// user; emptyMessage is shown when nothing is there and no filter is set.
function RecipeList({ mine, favorites, title, emptyMessage }) {
  // The filters live in the address (/?tag=Dessert&q=egg), so a reload, the back
  // button and a shared link keep them. Reading them here is like reading
  // navigation arguments in Compose: the URL is the state.
  const [searchParams, setSearchParams] = useSearchParams()
  const tag = searchParams.get('tag') ?? ''
  const q = searchParams.get('q') ?? ''

  // Which filters the results belong to. While they differ from the filters in
  // the address, the page is loading; no separate "loading" flag is needed.
  // mine and favorites are in it too: going from "My recipes" to "My favorites"
  // keeps this component, so its old results must not count.
  const filters = JSON.stringify([tag, q, mine, favorites])

  const [tags, setTags] = useState([])
  const [result, setResult] = useState(null) // { filters, items, total, error }
  const [loadingMore, setLoadingMore] = useState(false)

  let status = 'loading'
  if (result?.filters === filters) status = result.error ? 'error' : 'ready'
  const items = status === 'ready' ? result.items : []

  useEffect(() => {
    getTags()
      .then(setTags)
      .catch(() => setTags([]))
  }, [])

  // Runs on start and whenever tag or q changes, like LaunchedEffect(tag, q).
  useEffect(() => {
    // Set by the cleanup when the filters change again before the answer arrives,
    // so a late answer for old filters is ignored.
    let ignore = false
    getRecipes({ tag, q, mine, favorites, limit: PAGE_SIZE, offset: 0 })
      .then((data) => {
        if (!ignore) setResult({ filters, items: data.items, total: data.total, error: '' })
      })
      .catch((err) => {
        if (!ignore) setResult({ filters, items: [], total: 0, error: err.message })
      })
    return () => {
      ignore = true
    }
  }, [tag, q, mine, favorites, filters])

  async function loadMore() {
    setLoadingMore(true)
    try {
      const data = await getRecipes({
        tag,
        q,
        mine,
        favorites,
        limit: PAGE_SIZE,
        offset: items.length,
      })
      // Appends only if the results are still for the same filters.
      setResult((current) =>
        current.filters === filters
          ? { ...current, items: [...current.items, ...data.items], total: data.total }
          : current,
      )
    } catch (err) {
      setResult((current) =>
        current.filters === filters ? { ...current, error: err.message } : current,
      )
    } finally {
      setLoadingMore(false)
    }
  }

  // A heart click swaps in the recipe the server sent back.
  function replaceRecipe(updated) {
    setResult((current) => ({
      ...current,
      items: current.items.map((item) => (item.id === updated.id ? updated : item)),
    }))
  }

  // Changing the address re-runs the effect above, which starts at the first page.
  function setFilter(name, value) {
    const next = new URLSearchParams(searchParams)
    if (value) next.set(name, value)
    else next.delete(name)
    setSearchParams(next)
  }

  function handleSearch(event) {
    event.preventDefault()
    setFilter('q', new FormData(event.currentTarget).get('q').trim())
  }

  return (
    <main className="mx-auto flex max-w-6xl flex-col gap-4 p-4">
      {title && <h1 className="text-2xl font-semibold">{title}</h1>}
      <div className="flex flex-wrap gap-2">
        {[{ id: 'all', name: '' }, ...tags].map(({ id, name }) => (
          <button
            key={id}
            type="button"
            aria-pressed={tag === name}
            onClick={() => setFilter('tag', name)}
            className={`rounded-full border px-3 py-1 text-sm ${
              tag === name
                ? 'border-amber-600 bg-amber-600 text-white'
                : 'border-gray-300 hover:bg-gray-100'
            }`}
          >
            {name || 'All'}
          </button>
        ))}
      </div>

      {/* key={q} resets the box when q changes from outside, such as the back button. */}
      <form key={q} onSubmit={handleSearch} role="search" className="flex gap-2">
        <input
          name="q"
          type="search"
          defaultValue={q}
          aria-label="Search recipes"
          placeholder="Search title, description or ingredients"
          className="flex-1 rounded border border-gray-300 px-3 py-2"
        />
        <button type="submit" className="rounded bg-amber-600 px-4 py-2 text-white">
          Search
        </button>
      </form>

      {status === 'loading' && <p className="text-gray-500">Loading…</p>}
      {status === 'error' && <p className="text-red-600">{result.error}</p>}
      {status === 'ready' && items.length === 0 && (
        <p className="text-gray-500">{(!tag && !q && emptyMessage) || 'No recipes found.'}</p>
      )}
      {status === 'ready' && items.length > 0 && (
        <>
          <ul className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
            {items.map((recipe) => (
              <li key={recipe.id} className="flex">
                <RecipeCard recipe={recipe} onFavoriteChange={replaceRecipe} />
              </li>
            ))}
          </ul>
          {items.length < result.total && (
            <button
              type="button"
              onClick={loadMore}
              disabled={loadingMore}
              className="self-center rounded border border-gray-300 px-4 py-2 hover:bg-gray-100 disabled:opacity-50"
            >
              {loadingMore ? 'Loading…' : 'Load more'}
            </button>
          )}
        </>
      )}
    </main>
  )
}

export default RecipeList
