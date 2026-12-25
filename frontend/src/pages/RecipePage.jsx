import { useEffect, useState } from 'react'
import { Link, useLocation, useNavigate, useParams } from 'react-router-dom'
import FavoriteButton from '../components/FavoriteButton.jsx'
import { ArrowLeftIcon, ClockIcon, ExternalLinkIcon, ServingsIcon } from '../components/Icons.jsx'
import RecipeImage from '../components/RecipeImage.jsx'
import TagList from '../components/TagList.jsx'
import { youtubeId } from '../components/youtube.js'
import { deleteRecipe, getRecipe } from '../services/api.js'

// Ingredients and steps are stored as text with one item per line.
function lines(text) {
  return text
    .split('\n')
    .map((line) => line.trim())
    .filter(Boolean)
}

// The recipe's YouTube video, played in the page. youtube-nocookie.com sets no
// cookie until the video is played; YouTube refuses embeds that send no referrer.
function RecipeVideo({ id, title }) {
  return (
    <iframe
      src={`https://www.youtube-nocookie.com/embed/${id}`}
      title={`Video: ${title}`}
      loading="lazy"
      referrerPolicy="strict-origin-when-cross-origin"
      allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share"
      allowFullScreen
      className="aspect-video w-full rounded-3xl bg-stone-900 shadow-lg"
    />
  )
}

// Edit and Delete for your own recipe. Delete asks once more in place, without a popup.
function OwnerActions({ recipe }) {
  const navigate = useNavigate()
  const [confirming, setConfirming] = useState(false)
  const [deleting, setDeleting] = useState(false)
  const [error, setError] = useState('')

  async function handleDelete() {
    setDeleting(true)
    setError('')
    try {
      await deleteRecipe(recipe.id)
      navigate('/my-recipes')
    } catch (err) {
      setError(err.message)
      setDeleting(false)
    }
  }

  return (
    <div className="flex flex-col gap-2">
      <div className="flex flex-wrap items-center gap-3">
        <Link to={`/recipes/${recipe.id}/edit`} className="btn btn-secondary">
          Edit
        </Link>
        {confirming ? (
          <>
            <span className="text-sm font-medium">Delete this recipe?</span>
            <button
              type="button"
              onClick={handleDelete}
              disabled={deleting}
              className="btn btn-danger"
            >
              {deleting ? 'Deleting…' : 'Yes, delete'}
            </button>
            <button
              type="button"
              onClick={() => setConfirming(false)}
              disabled={deleting}
              className="btn btn-secondary"
            >
              Cancel
            </button>
          </>
        ) : (
          <button
            type="button"
            onClick={() => setConfirming(true)}
            className="btn border border-red-200 bg-white text-red-700 hover:bg-red-50"
          >
            Delete
          </button>
        )}
      </div>
      {error && (
        <p role="alert" className="text-red-600">
          {error}
        </p>
      )}
    </div>
  )
}

function RecipePage() {
  const { id } = useParams()
  // The list the card was opened from, with its filters (see RecipeCard). A
  // recipe opened from a link or a reload has none and goes back to all recipes.
  const backTo = useLocation().state?.from ?? '/'
  // Remembers which id the answer is for: while it differs from the address,
  // the page is loading.
  const [result, setResult] = useState(null) // { id, recipe, error }
  const loaded = result?.id === id
  const recipe = loaded ? result.recipe : null
  const error = loaded ? result.error : ''
  // null when the recipe has no video, or a link that isn't a YouTube video.
  const videoId = recipe?.video_url ? youtubeId(recipe.video_url) : null

  useEffect(() => {
    let ignore = false
    getRecipe(id)
      .then((data) => {
        if (!ignore) setResult({ id, recipe: data, error: '' })
      })
      .catch((err) => {
        const message = err.status === 404 ? 'Recipe not found' : err.message
        if (!ignore) setResult({ id, recipe: null, error: message })
      })
    return () => {
      ignore = true
    }
  }, [id])

  return (
    <main className="mx-auto flex max-w-6xl flex-col gap-6 px-4 pt-6 pb-12">
      <Link
        to={backTo}
        className="flex items-center gap-1.5 self-start text-sm font-semibold text-stone-600 hover:text-brand"
      >
        <ArrowLeftIcon className="h-4 w-4" />
        Back to recipes
      </Link>
      {error && <p className="text-red-600">{error}</p>}
      {!loaded && <p className="text-stone-500">Loading…</p>}
      {recipe && (
        <article className="flex flex-col gap-8">
          <header className="flex flex-col gap-3">
            <h1 className="text-3xl font-extrabold tracking-tight sm:text-4xl">{recipe.title}</h1>
            {recipe.description && (
              <p className="max-w-3xl text-lg leading-relaxed text-stone-600">
                {recipe.description}
              </p>
            )}
          </header>

          {/* The video, when there is one, is the page's main element, right under the title. */}
          {videoId && <RecipeVideo id={videoId} title={recipe.title} />}

          {/* One bar with everything about the recipe: tags, time, servings, the
              original page and the heart. */}
          <section
            aria-label="About this recipe"
            className="card flex flex-wrap items-center justify-between gap-4 px-6 py-4"
          >
            <div className="flex flex-wrap items-center gap-x-5 gap-y-2 text-sm font-medium text-stone-600">
              <TagList tags={recipe.tags} />
              {recipe.cook_minutes && (
                <span className="flex items-center gap-1.5">
                  <ClockIcon className="h-5 w-5 text-brand" />
                  {recipe.cook_minutes} min
                </span>
              )}
              {recipe.servings && (
                <span className="flex items-center gap-1.5">
                  <ServingsIcon className="h-5 w-5 text-brand" />
                  {recipe.servings} servings
                </span>
              )}
            </div>
            <div className="flex items-center gap-3">
              {recipe.source_url && (
                // noopener: the opened page can't control this tab; noreferrer: it isn't told where you came from.
                <a
                  href={recipe.source_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="btn btn-secondary gap-1.5"
                >
                  View original recipe
                  <ExternalLinkIcon className="h-4 w-4" />
                </a>
              )}
              <FavoriteButton
                recipe={recipe}
                onChange={(updated) => setResult((current) => ({ ...current, recipe: updated }))}
                className="shrink-0 ring-1 ring-stone-200"
              />
            </div>
            {recipe.is_mine && (
              <div className="w-full border-t border-stone-100 pt-4">
                <OwnerActions recipe={recipe} />
              </div>
            )}
          </section>

          {/* Left: the photo, then the ingredients, which stay in view while scrolling
              (the column is as tall as the steps, so the card has room to stick).
              Right: the steps. On a phone everything stacks. */}
          <div className="grid gap-6 lg:grid-cols-[minmax(0,1fr)_minmax(0,2fr)] lg:gap-10">
            <div className="flex flex-col gap-6">
              <RecipeImage recipe={recipe} className="rounded-3xl shadow-sm" />
              <section className="card p-6 lg:sticky lg:top-24">
                <h2 className="mb-4 text-xl font-bold">Ingredients</h2>
                <ul className="flex flex-col divide-y divide-stone-100">
                  {lines(recipe.ingredients).map((line, index) => (
                    <li key={index} className="py-2">
                      {line}
                    </li>
                  ))}
                </ul>
              </section>
            </div>
            <section className="self-start">
              <h2 className="mb-4 text-xl font-bold">Steps</h2>
              {/* The big numbers are drawn by CSS (a counter in ::before), so they
                  aren't part of the step's text; the <ol> still tells screen
                  readers the steps are numbered. */}
              <ol className="flex flex-col gap-5 [counter-reset:step]">
                {lines(recipe.steps).map((line, index) => (
                  <li
                    key={index}
                    className="flex gap-4 leading-relaxed [counter-increment:step] before:flex before:h-9 before:w-9 before:shrink-0 before:items-center before:justify-center before:rounded-full before:bg-brand-light before:font-bold before:text-brand before:content-[counter(step)]"
                  >
                    <span className="pt-1">{line}</span>
                  </li>
                ))}
              </ol>
            </section>
          </div>
        </article>
      )}
    </main>
  )
}

export default RecipePage
