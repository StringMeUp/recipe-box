import { useState } from 'react'
import { Link } from 'react-router-dom'
import RecipeCard from '../components/RecipeCard.jsx'
import { answerParts, listTitle } from '../components/askAnswer.js'
import { ask } from '../services/api.js'

const MIN_LENGTH = 3
const MAX_LENGTH = 300

function Ask() {
  const [question, setQuestion] = useState('')
  const [asking, setAsking] = useState(false)
  const [error, setError] = useState('')
  const [result, setResult] = useState(null) // { answer, sources } from the API

  async function handleSubmit(event) {
    event.preventDefault()
    const trimmed = question.trim()
    if (trimmed.length < MIN_LENGTH || trimmed.length > MAX_LENGTH) {
      setError(`Ask a question of ${MIN_LENGTH} to ${MAX_LENGTH} characters.`)
      return
    }
    setAsking(true)
    setError('')
    setResult(null)
    try {
      setResult(await ask(trimmed))
    } catch (err) {
      setError(err.message)
    } finally {
      setAsking(false)
    }
  }

  // The heart on a card sends back the changed recipe; it replaces the old one.
  function replaceRecipe(updated) {
    setResult((current) => ({
      ...current,
      sources: current.sources.map((recipe) => (recipe.id === updated.id ? updated : recipe)),
    }))
  }

  return (
    <main className="mx-auto flex max-w-6xl flex-col gap-4 p-4">
      <h1 className="text-2xl font-semibold">Ask</h1>
      <form onSubmit={handleSubmit} className="flex flex-col gap-2 sm:flex-row">
        <label htmlFor="question" className="sr-only">
          Your question
        </label>
        <input
          id="question"
          value={question}
          onChange={(event) => setQuestion(event.target.value)}
          maxLength={MAX_LENGTH}
          placeholder="What can I cook with eggs in 20 minutes?"
          className="flex-1 rounded border border-gray-300 px-3 py-2"
        />
        <button
          type="submit"
          disabled={asking}
          className="rounded bg-amber-600 px-4 py-2 text-white disabled:opacity-50"
        >
          {asking ? 'Thinking…' : 'Ask'}
        </button>
      </form>

      {asking && <p className="text-gray-500">Thinking… this can take a few seconds.</p>}
      {error && (
        <p role="alert" className="text-red-600">
          {error}
        </p>
      )}

      {result && (
        <>
          {result.answer !== null ? (
            <p className="rounded-lg bg-amber-50 p-4 leading-relaxed">
              {answerParts(result.answer, result.sources).map((part, i) =>
                part.id !== undefined ? (
                  <Link
                    key={i}
                    to={`/recipes/${part.id}`}
                    className="font-medium text-blue-600 hover:underline"
                  >
                    [{part.n}]
                  </Link>
                ) : (
                  part.text
                ),
              )}
            </p>
          ) : (
            <p className="text-gray-600">
              The AI answer isn't available right now, so here are the recipes that match words
              of your question.
            </p>
          )}

          {result.sources.length > 0 ? (
            <section className="flex flex-col gap-3">
              <h2 className="text-lg font-semibold">{listTitle(result.answer, result.sources)}</h2>
              {/* Numbered 1, 2, … in the API's order, so [n] in the answer is card n. */}
              <ol className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
                {result.sources.map((recipe, i) => (
                  <li key={recipe.id} className="relative flex">
                    <RecipeCard recipe={recipe} onFavoriteChange={replaceRecipe} />
                    <span
                      aria-label={`Recipe ${i + 1}`}
                      className="absolute top-2 left-2 flex h-7 w-7 items-center justify-center rounded-full bg-white text-sm font-semibold shadow"
                    >
                      {i + 1}
                    </span>
                  </li>
                ))}
              </ol>
            </section>
          ) : (
            result.answer === null && <p className="text-gray-500">No recipes found.</p>
          )}
        </>
      )}
    </main>
  )
}

export default Ask
