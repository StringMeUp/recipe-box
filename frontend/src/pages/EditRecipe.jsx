import { useEffect, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import RecipeForm from '../components/RecipeForm.jsx'
import { getRecipe, updateRecipe } from '../services/api.js'

function EditRecipe() {
  const { id } = useParams()
  const navigate = useNavigate()
  const [result, setResult] = useState(null) // { id, recipe, error }, as on RecipePage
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

  async function handleSubmit(body) {
    await updateRecipe(id, body)
    navigate(`/recipes/${id}`)
  }

  return (
    <main className="mx-auto flex max-w-2xl flex-col gap-6 px-4 pt-6 pb-12">
      <Link
        to={`/recipes/${id}`}
        className="self-start text-sm font-semibold text-stone-600 hover:text-brand"
      >
        ← Back to the recipe
      </Link>
      <h1 className="text-3xl font-extrabold tracking-tight">Edit recipe</h1>
      {!loaded && <p className="text-stone-500">Loading…</p>}
      {error && <p className="text-red-600">{error}</p>}
      {/* The API would answer 403 anyway; this says so before any typing. */}
      {recipe && !recipe.is_mine && (
        <p className="text-red-600">You can only edit your own recipes.</p>
      )}
      {recipe?.is_mine && <RecipeForm recipe={recipe} onSubmit={handleSubmit} />}
    </main>
  )
}

export default EditRecipe
