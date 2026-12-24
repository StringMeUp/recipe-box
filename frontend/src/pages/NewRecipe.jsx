import { useNavigate } from 'react-router-dom'
import RecipeForm from '../components/RecipeForm.jsx'
import { createRecipe } from '../services/api.js'

function NewRecipe() {
  const navigate = useNavigate()

  // An error thrown here is shown by the form.
  async function handleSubmit(body) {
    const recipe = await createRecipe(body)
    navigate(`/recipes/${recipe.id}`)
  }

  return (
    <main className="mx-auto flex max-w-2xl flex-col gap-4 p-4">
      <h1 className="text-2xl font-semibold">New recipe</h1>
      <RecipeForm onSubmit={handleSubmit} />
    </main>
  )
}

export default NewRecipe
