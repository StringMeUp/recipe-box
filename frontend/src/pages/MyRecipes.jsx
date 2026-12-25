import { Link } from 'react-router-dom'
import RecipeList from '../components/RecipeList.jsx'

function MyRecipes() {
  return (
    <RecipeList
      mine
      title="My recipes"
      emptyMessage={
        <>
          You haven't written a recipe yet.{' '}
          <Link to="/recipes/new" className="link">
            New recipe
          </Link>
        </>
      }
    />
  )
}

export default MyRecipes
