import { Route, Routes } from 'react-router-dom'
import Header from './components/Header.jsx'
import RequireAuth from './components/RequireAuth.jsx'
import Ask from './pages/Ask.jsx'
import EditRecipe from './pages/EditRecipe.jsx'
import Home from './pages/Home.jsx'
import Login from './pages/Login.jsx'
import MyFavorites from './pages/MyFavorites.jsx'
import MyRecipes from './pages/MyRecipes.jsx'
import NewRecipe from './pages/NewRecipe.jsx'
import RecipePage from './pages/RecipePage.jsx'
import Register from './pages/Register.jsx'

// Pages that need a login are wrapped in RequireAuth, which sends a visitor to /login.
function App() {
  return (
    // A column as tall as the screen, so the footer stays at the bottom of a short page.
    <div className="flex min-h-screen flex-col">
      <Header />
      <div className="flex-1">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/recipes/:id" element={<RecipePage />} />
          <Route
            path="/recipes/new"
            element={
              <RequireAuth>
                <NewRecipe />
              </RequireAuth>
            }
          />
          <Route
            path="/recipes/:id/edit"
            element={
              <RequireAuth>
                <EditRecipe />
              </RequireAuth>
            }
          />
          <Route
            path="/my-recipes"
            element={
              <RequireAuth>
                <MyRecipes />
              </RequireAuth>
            }
          />
          <Route
            path="/favorites"
            element={
              <RequireAuth>
                <MyFavorites />
              </RequireAuth>
            }
          />
          <Route
            path="/ask"
            element={
              <RequireAuth>
                <Ask />
              </RequireAuth>
            }
          />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
        </Routes>
      </div>
      <footer className="border-t border-stone-200 py-6 text-center text-sm text-stone-500">
        Recipe Box · recipes written by our users and imported from TheMealDB
      </footer>
    </div>
  )
}

export default App
