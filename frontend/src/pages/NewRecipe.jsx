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
    <main className="mx-auto flex max-w-2xl flex-col gap-6 px-4 pt-6 pb-12">
      <h1 className="text-3xl font-extrabold tracking-tight">New recipe</h1>
      <RecipeForm onSubmit={handleSubmit} />
    </main>
  )
}

export default NewRecipe
