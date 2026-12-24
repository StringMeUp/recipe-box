import { useEffect, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import FavoriteButton from '../components/FavoriteButton.jsx'
import RecipeImage from '../components/RecipeImage.jsx'
import TagList from '../components/TagList.jsx'
import { deleteRecipe, getRecipe } from '../services/api.js'

// Ingredients and steps are stored as text with one item per line.
function lines(text) {
  return text
    .split('\n')
    .map((line) => line.trim())
    .filter(Boolean)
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
        <Link
          to={`/recipes/${recipe.id}/edit`}
          className="rounded border border-gray-300 px-3 py-1 hover:bg-gray-100"
        >
          Edit
        </Link>
        {confirming ? (
          <>
            <span>Delete this recipe?</span>
            <button
              type="button"
              onClick={handleDelete}
              disabled={deleting}
              className="rounded bg-red-600 px-3 py-1 text-white disabled:opacity-50"
            >
              {deleting ? 'Deleting…' : 'Yes, delete'}
            </button>
            <button
              type="button"
              onClick={() => setConfirming(false)}
              disabled={deleting}
              className="rounded border border-gray-300 px-3 py-1 hover:bg-gray-100"
            >
              Cancel
            </button>
          </>
        ) : (
          <button
            type="button"
            onClick={() => setConfirming(true)}
            className="rounded border border-red-300 px-3 py-1 text-red-700 hover:bg-red-50"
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
  // Remembers which id the answer is for: while it differs from the address,
  // the page is loading.
  const [result, setResult] = useState(null) // { id, recipe, error }
  const loaded = result?.id === id
  const recipe = loaded ? result.recipe : null
  const error = loaded ? result.error : ''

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
    <main className="mx-auto flex max-w-3xl flex-col gap-4 p-4">
      <Link to="/" className="text-sm text-blue-600 hover:underline">
        ← All recipes
      </Link>
      {error && <p className="text-red-600">{error}</p>}
      {!loaded && <p className="text-gray-500">Loading…</p>}
      {recipe && (
        <article className="flex flex-col gap-4">
          <RecipeImage recipe={recipe} className="rounded-lg" />
          <div className="flex items-start justify-between gap-4">
            <h1 className="text-2xl font-semibold">{recipe.title}</h1>
            <FavoriteButton
              recipe={recipe}
              onChange={(updated) => setResult((current) => ({ ...current, recipe: updated }))}
              className="shrink-0 border border-gray-200"
            />
          </div>
          {recipe.is_mine && <OwnerActions recipe={recipe} />}
          {recipe.description && <p className="text-gray-700">{recipe.description}</p>}
          <div className="flex flex-wrap items-center gap-4 text-sm text-gray-600">
            {recipe.cook_minutes && <span>{recipe.cook_minutes} min</span>}
            {recipe.servings && <span>{recipe.servings} servings</span>}
            <TagList tags={recipe.tags} />
          </div>
          <section>
            <h2 className="mb-2 text-lg font-semibold">Ingredients</h2>
            <ul className="list-disc space-y-1 pl-5">
              {lines(recipe.ingredients).map((line, index) => (
                <li key={index}>{line}</li>
              ))}
            </ul>
          </section>
          <section>
            <h2 className="mb-2 text-lg font-semibold">Steps</h2>
            <ol className="list-decimal space-y-2 pl-5">
              {lines(recipe.steps).map((line, index) => (
                <li key={index}>{line}</li>
              ))}
            </ol>
          </section>
        </article>
      )}
    </main>
  )
}

export default RecipePage
