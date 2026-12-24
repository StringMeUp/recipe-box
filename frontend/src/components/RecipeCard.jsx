import { Link } from 'react-router-dom'
import RecipeImage from './RecipeImage.jsx'
import TagList from './TagList.jsx'

// One card in the grid. The whole card is a link to the recipe page.
function RecipeCard({ recipe }) {
  return (
    <Link
      to={`/recipes/${recipe.id}`}
      className="flex w-full flex-col overflow-hidden rounded-lg border border-gray-200 hover:shadow-md"
    >
      <RecipeImage recipe={recipe} />
      <div className="flex flex-1 flex-col gap-2 p-3">
        <h2 className="font-semibold">{recipe.title}</h2>
        {recipe.description && (
          <p className="line-clamp-2 text-sm text-gray-600">{recipe.description}</p>
        )}
        <div className="mt-auto flex items-center justify-between gap-2">
          <TagList tags={recipe.tags} />
          {recipe.cook_minutes && (
            <span className="shrink-0 text-xs text-gray-500">{recipe.cook_minutes} min</span>
          )}
        </div>
      </div>
    </Link>
  )
}

export default RecipeCard
