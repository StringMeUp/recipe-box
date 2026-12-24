import { Link } from 'react-router-dom'
import FavoriteButton from './FavoriteButton.jsx'
import RecipeImage from './RecipeImage.jsx'
import TagList from './TagList.jsx'

// One card in the grid. The card is a link to the recipe page; the heart is a
// button laid over the image next to the link, not inside it, so a click on
// the heart doesn't open the recipe (and a button inside a link isn't valid HTML).
function RecipeCard({ recipe, onFavoriteChange }) {
  return (
    <div className="relative flex w-full">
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
      <FavoriteButton
        recipe={recipe}
        onChange={onFavoriteChange}
        className="absolute top-2 right-2"
      />
    </div>
  )
}

export default RecipeCard
