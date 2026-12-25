import { PlateIcon } from './Icons.jsx'

// The recipe's picture, or a soft placeholder of the same shape when it has
// none, so every card in the grid has the same height. The box is square
// because TheMealDB's photos are square: they show whole, not cropped. A
// photo of another shape is cropped to fill the box (object-cover), never
// stretched. className sizes and
// rounds the box; imgClassName goes on the picture only (the hover zoom).
function RecipeImage({ recipe, className = '', imgClassName = '' }) {
  if (!recipe.image_url) {
    return (
      <div
        aria-hidden="true"
        className={`flex aspect-square w-full items-center justify-center bg-gradient-to-br from-brand-light to-peach text-brand/40 ${className}`}
      >
        <PlateIcon className="h-14 w-14" strokeWidth="1.5" />
      </div>
    )
  }
  return (
    <div className={`aspect-square w-full overflow-hidden bg-stone-100 ${className}`}>
      <img
        src={recipe.image_url}
        alt={recipe.title}
        className={`h-full w-full object-cover ${imgClassName}`}
      />
    </div>
  )
}

export default RecipeImage
