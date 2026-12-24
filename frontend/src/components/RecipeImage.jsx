// The recipe's picture, or a grey box of the same shape when it has none,
// so every card in the grid has the same height.
function RecipeImage({ recipe, className = '' }) {
  if (!recipe.image_url) {
    return <div aria-hidden="true" className={`aspect-video w-full bg-gray-200 ${className}`} />
  }
  return (
    <img
      src={recipe.image_url}
      alt={recipe.title}
      className={`aspect-video w-full object-cover ${className}`}
    />
  )
}

export default RecipeImage
