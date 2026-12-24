import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import RecipeImage from '../components/RecipeImage.jsx'
import TagList from '../components/TagList.jsx'
import { getRecipe } from '../services/api.js'

// Ingredients and steps are stored as text with one item per line.
function lines(text) {
  return text
    .split('\n')
    .map((line) => line.trim())
    .filter(Boolean)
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
          <h1 className="text-2xl font-semibold">{recipe.title}</h1>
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
