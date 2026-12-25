import { useState } from 'react'
import { Link } from 'react-router-dom'
import { SparkIcon } from '../components/Icons.jsx'
import RecipeCard from '../components/RecipeCard.jsx'
import { answerParts, listTitle } from '../components/askAnswer.js'
import { ask } from '../services/api.js'

const MIN_LENGTH = 3
const MAX_LENGTH = 300
const EXAMPLES = [
  'What can I cook with eggs in 20 minutes?',
  'Something sweet without an oven',
  'A warm vegetarian dinner',
]

function Ask() {
  const [question, setQuestion] = useState('')
  const [asking, setAsking] = useState(false)
  const [error, setError] = useState('')
  const [result, setResult] = useState(null) // { answer, sources } from the API

  function handleSubmit(event) {
    event.preventDefault()
    send(question)
  }

  // An example question fills the box and is asked at once.
  function askExample(example) {
    setQuestion(example)
    send(example)
  }

  async function send(text) {
    const trimmed = text.trim()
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
    <main className="mx-auto flex max-w-6xl flex-col gap-6 px-4 pt-6 pb-12">
      <section className="card flex flex-col gap-4 p-6 sm:p-8">
        <div className="flex flex-col gap-2">
          <h1 className="flex items-center gap-2 text-3xl font-extrabold tracking-tight">
            <SparkIcon className="h-7 w-7 text-brand" />
            Ask
          </h1>
          <p className="text-stone-600">
            Ask in your own words. The answer is written from the recipes in the collection and
            links to them.
          </p>
        </div>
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
            className="input flex-1 rounded-full"
          />
          <button type="submit" disabled={asking} className="btn btn-primary">
            {asking ? 'Thinking…' : 'Ask'}
          </button>
        </form>
        <div className="flex flex-wrap items-center gap-2 text-sm">
          <span className="text-stone-500">Try:</span>
          {EXAMPLES.map((example) => (
            <button
              key={example}
              type="button"
              onClick={() => askExample(example)}
              disabled={asking}
              className="chip"
            >
              {example}
            </button>
          ))}
        </div>
      </section>

      {asking && <p className="text-stone-500">Thinking… this can take a few seconds.</p>}
      {error && (
        <p role="alert" className="text-red-600">
          {error}
        </p>
      )}

      {result && (
        <>
          {result.answer !== null ? (
            <p className="rounded-2xl border border-brand/15 bg-brand-light p-5 text-lg leading-relaxed">
              {answerParts(result.answer, result.sources).map((part, i) =>
                part.id !== undefined ? (
                  <Link key={i} to={`/recipes/${part.id}`} className="link">
                    [{part.n}]
                  </Link>
                ) : (
                  part.text
                ),
              )}
            </p>
          ) : (
            <p className="text-stone-600">
              The AI answer isn't available right now, so here are the recipes that match words of
              your question.
            </p>
          )}

          {result.sources.length > 0 ? (
            <section className="flex flex-col gap-3">
              <h2 className="text-xl font-bold">{listTitle(result.answer, result.sources)}</h2>
              {/* Numbered 1, 2, … in the API's order, so [n] in the answer is card n. */}
              <ol className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
                {result.sources.map((recipe, i) => (
                  <li key={recipe.id} className="relative flex">
                    <RecipeCard recipe={recipe} onFavoriteChange={replaceRecipe} />
                    <span
                      aria-label={`Recipe ${i + 1}`}
                      className="absolute top-3 left-3 flex h-8 w-8 items-center justify-center rounded-full bg-brand text-sm font-bold text-white shadow-md"
                    >
                      {i + 1}
                    </span>
                  </li>
                ))}
              </ol>
            </section>
          ) : (
            result.answer === null && <p className="text-stone-500">No recipes found.</p>
          )}
        </>
      )}
    </main>
  )
}

export default Ask
