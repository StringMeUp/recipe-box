import { Link, useLocation } from 'react-router-dom'
import FavoriteButton from './FavoriteButton.jsx'
import { ClockIcon, PlayIcon } from './Icons.jsx'
import RecipeImage from './RecipeImage.jsx'
import TagList from './TagList.jsx'
import { youtubeId } from './youtube.js'

// One card in the grid. The card is a link to the recipe page; the heart is a
// button laid over the image next to the link, not inside it, so a click on
// the heart doesn't open the recipe (and a button inside a link isn't valid HTML).
//
// The link carries the list it was opened from (address and filters) as router
// state, so the recipe page's back link can return there. Like passing an
// argument along with a navigate() call in Compose Navigation.
function RecipeCard({ recipe, onFavoriteChange }) {
  const location = useLocation()
  return (
    <div className="group relative flex w-full">
      <Link
        to={`/recipes/${recipe.id}`}
        state={{ from: location.pathname + location.search }}
        className="card flex w-full flex-col overflow-hidden transition-shadow hover:shadow-lg"
      >
        <div className="relative">
          <RecipeImage
            recipe={recipe}
            imgClassName="transition-transform duration-300 group-hover:scale-105"
          />
          {/* The same check as the recipe page, so the badge only shows when the page plays a video. */}
          {recipe.video_url && youtubeId(recipe.video_url) && (
            <span className="absolute bottom-3 left-3 flex items-center gap-1 rounded-full bg-stone-900/80 px-2.5 py-1 text-xs font-semibold text-white">
              <PlayIcon className="h-3.5 w-3.5" />
              Video
            </span>
          )}
        </div>
        <div className="flex flex-1 flex-col gap-2 p-4">
          <h2 className="leading-snug font-bold">{recipe.title}</h2>
          {recipe.description && (
            <p className="line-clamp-2 text-sm text-stone-600">{recipe.description}</p>
          )}
          <div className="mt-auto flex items-center justify-between gap-2 pt-2">
            <TagList tags={recipe.tags} />
            {recipe.cook_minutes && (
              <span className="flex shrink-0 items-center gap-1 text-xs font-medium text-stone-500">
                <ClockIcon className="h-4 w-4" />
                {recipe.cook_minutes} min
              </span>
            )}
          </div>
        </div>
      </Link>
      <FavoriteButton
        recipe={recipe}
        onChange={onFavoriteChange}
        className="absolute top-3 right-3"
      />
    </div>
  )
}

export default RecipeCard
