import { useCallback, useEffect, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import RecipeCard from './RecipeCard.jsx'
import SearchBox from './SearchBox.jsx'
import { getRecipes, getTags } from '../services/api.js'

const PAGE_SIZE = 12
const PLACEHOLDER_COUNT = 8

// Grey cards in the shape of real ones, shown while the first page loads.
function PlaceholderCards() {
  return (
    <div role="status" aria-label="Loading recipes">
      <ul className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
        {Array.from({ length: PLACEHOLDER_COUNT }, (_, index) => (
          <li key={index} aria-hidden="true" className="card animate-pulse overflow-hidden">
            <div className="aspect-square bg-stone-200" />
            <div className="flex flex-col gap-2 p-4">
              <div className="h-4 w-3/4 rounded bg-stone-200" />
              <div className="h-3 w-full rounded bg-stone-100" />
              <div className="h-3 w-1/2 rounded bg-stone-100" />
            </div>
          </li>
        ))}
      </ul>
    </div>
  )
}

// The list behind the home page, "My recipes" and "My favorites": search, tag
// chips, grid and "Load more". mine and favorites narrow it for the logged-in
// user; emptyMessage is shown when nothing is there and no filter is set.
// The home page passes hero, which puts the heading and search in a big banner.
function RecipeList({ mine, favorites, title, emptyMessage, hero }) {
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

  // A heart click swaps in the recipe the server sent back. On "My favorites" an
  // unfavorited recipe leaves the list instead, and the total drops with it, so
  // "Load more" still asks for the right offset.
  function replaceRecipe(updated) {
    setResult((current) =>
      favorites && !updated.is_favorite
        ? {
            ...current,
            items: current.items.filter((item) => item.id !== updated.id),
            total: current.total - 1,
          }
        : {
            ...current,
            items: current.items.map((item) => (item.id === updated.id ? updated : item)),
          },
    )
  }

  // Changing the address re-runs the effect above, which starts at the first page.
  function setTag(name) {
    const next = new URLSearchParams(searchParams)
    if (name) next.set('tag', name)
    else next.delete('tag')
    setSearchParams(next)
  }

  // Starting a search adds an entry to the history, so the back button returns
  // to the list without it. Changing a search that is already there replaces
  // its entry, so the back button doesn't step through every typed letter.
  // useCallback keeps the same function between renders while the address
  // stays the same, so the search box's waiting timer isn't restarted by every
  // render (like remember { } around a lambda in Compose).
  const search = useCallback(
    (text) => {
      const next = new URLSearchParams(searchParams)
      if (text) next.set('q', text)
      else next.delete('q')
      setSearchParams(next, { replace: searchParams.has('q') })
    },
    [searchParams, setSearchParams],
  )

  function clearFilters() {
    setSearchParams({})
  }

  const filtered = Boolean(tag || q)

  const searchBox = <SearchBox q={q} onSearch={search} large={hero} />

  const tagChips = (
    <div className="flex flex-wrap gap-2">
      {[{ id: 'all', name: '' }, ...tags].map(({ id, name }) => (
        <button
          key={id}
          type="button"
          aria-pressed={tag === name}
          onClick={() => setTag(name)}
          className={`chip ${tag === name ? 'chip-active' : ''}`}
        >
          {name || 'All'}
        </button>
      ))}
    </div>
  )

  return (
    <main className="mx-auto flex max-w-6xl flex-col gap-6 px-4 pt-6 pb-12">
      {hero ? (
        <section className="relative overflow-hidden rounded-3xl bg-brand px-6 py-10 text-white sm:px-12 sm:py-14">
          {/* Two soft circles for depth; decoration only. */}
          <div
            aria-hidden="true"
            className="absolute -top-24 -right-16 h-72 w-72 rounded-full bg-white/10"
          />
          <div
            aria-hidden="true"
            className="absolute -bottom-28 left-1/3 h-64 w-64 rounded-full bg-peach/20"
          />
          <div className="relative flex max-w-2xl flex-col gap-5">
            <h1 className="text-3xl font-extrabold tracking-tight sm:text-5xl">
              Find your next favourite dish
            </h1>
            <p className="text-base text-white/85 sm:text-lg">
              Recipes from home cooks and kitchens around the world, with new ones every day.
            </p>
            {searchBox}
          </div>
        </section>
      ) : (
        <div className="flex flex-col gap-4">
          {title && <h1 className="text-3xl font-extrabold tracking-tight">{title}</h1>}
          <div className="max-w-2xl">{searchBox}</div>
        </div>
      )}

      {tagChips}

      {status === 'loading' && <PlaceholderCards />}
      {status === 'error' && (
        <p role="alert" className="text-red-600">
          {result.error}
        </p>
      )}
      {status === 'ready' && items.length === 0 && (
        <div className="card flex flex-col items-center gap-4 px-6 py-12 text-center text-stone-600">
          {filtered ? (
            <>
              <p>No recipes match your filters.</p>
              <button type="button" onClick={clearFilters} className="btn btn-secondary">
                Clear filters
              </button>
            </>
          ) : (
            <p>{emptyMessage || 'No recipes found.'}</p>
          )}
        </div>
      )}
      {status === 'ready' && items.length > 0 && (
        <>
          <p className="text-sm font-medium text-stone-500">
            {result.total} {result.total === 1 ? 'recipe' : 'recipes'}
          </p>
          <ul className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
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
              className="btn btn-secondary self-center"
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
