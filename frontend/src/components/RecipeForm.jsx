import { useEffect, useState } from 'react'
import { getTags } from '../services/api.js'

const MAX_TAGS = 3

// Every field is kept as the text in its box; toBody turns it into the API's types.
const EMPTY = {
  title: '',
  description: '',
  image_url: '',
  cook_minutes: '',
  servings: '',
  ingredients: '',
  steps: '',
}

function toValues(recipe) {
  if (!recipe) return EMPTY
  return Object.fromEntries(
    Object.keys(EMPTY).map((name) => [name, recipe[name] == null ? '' : String(recipe[name])]),
  )
}

function wholeNumberError(text, min, max, label) {
  const value = text.trim()
  if (!value) return null
  if (!/^\d+$/.test(value) || Number(value) < min || Number(value) > max) {
    return `${label} must be a whole number from ${min} to ${max}.`
  }
  return null
}

// The same rules as the API (backend/app/schemas/recipe.py), so most mistakes
// are shown before anything is sent. Returns { field: message } for each problem.
function validate(values) {
  const errors = {}
  const title = values.title.trim()
  if (!title) errors.title = 'Title is required.'
  else if (title.length > 200) errors.title = 'Title can be at most 200 characters.'
  if (values.description.trim().length > 500) {
    errors.description = 'Description can be at most 500 characters.'
  }
  const imageUrl = values.image_url.trim()
  if (imageUrl && !/^https?:\/\/\S+$/i.test(imageUrl)) {
    errors.image_url = 'Image URL must start with http:// or https://.'
  }
  const minutes = wholeNumberError(values.cook_minutes, 1, 1440, 'Cooking time')
  if (minutes) errors.cook_minutes = minutes
  const servings = wholeNumberError(values.servings, 1, 50, 'Servings')
  if (servings) errors.servings = servings
  if (!values.ingredients.trim()) errors.ingredients = 'Add at least one ingredient.'
  if (!values.steps.trim()) errors.steps = 'Add at least one step.'
  return errors
}

// Empty optional fields become null, and the two numbers become numbers.
function toBody(values, tags) {
  const text = (name) => values[name].trim() || null
  const number = (name) => (values[name].trim() ? Number(values[name]) : null)
  return {
    title: values.title.trim(),
    description: text('description'),
    image_url: text('image_url'),
    cook_minutes: number('cook_minutes'),
    servings: number('servings'),
    ingredients: values.ingredients.trim(),
    steps: values.steps.trim(),
    tags,
  }
}

// One labelled box with its error underneath. aria-invalid and aria-describedby
// let screen readers (and tests) tie the error to the box.
function Field({ name, label, error, hint, multiline, value, onChange, ...inputProps }) {
  const Input = multiline ? 'textarea' : 'input'
  return (
    <div className="flex flex-1 flex-col gap-1">
      <label className="flex flex-col gap-1">
        <span>
          {label}
          {hint && <span className="ml-1 text-sm text-gray-500">({hint})</span>}
        </span>
        <Input
          name={name}
          value={value}
          onChange={(event) => onChange(name, event.target.value)}
          aria-invalid={Boolean(error)}
          aria-describedby={error ? `${name}-error` : undefined}
          className={`rounded border px-3 py-2 ${error ? 'border-red-500' : 'border-gray-300'}`}
          {...inputProps}
        />
      </label>
      {error && (
        <span id={`${name}-error`} className="text-sm text-red-600">
          {error}
        </span>
      )}
    </div>
  )
}

// The form for a new recipe and for editing one. onSubmit(body) sends it and
// throws an ApiError when the server refuses; the form shows that error.
function RecipeForm({ recipe = null, onSubmit }) {
  const [values, setValues] = useState(() => toValues(recipe))
  const [tags, setTags] = useState(() => recipe?.tags ?? [])
  const [allTags, setAllTags] = useState([])
  const [errors, setErrors] = useState({})
  const [formError, setFormError] = useState('')
  const [sending, setSending] = useState(false)

  useEffect(() => {
    getTags()
      .then(setAllTags)
      .catch(() => setAllTags([]))
  }, [])

  function setValue(name, value) {
    setValues((current) => ({ ...current, [name]: value }))
  }

  function toggleTag(name) {
    setTags((current) =>
      current.includes(name) ? current.filter((tag) => tag !== name) : [...current, name],
    )
  }

  async function handleSubmit(event) {
    event.preventDefault()
    const found = validate(values)
    setErrors(found)
    setFormError('')
    if (Object.keys(found).length > 0) return

    setSending(true)
    try {
      await onSubmit(toBody(values, tags))
    } catch (err) {
      // A 422 that names fields is shown at those fields; anything else above Save.
      const fields = err.fields ?? {}
      setErrors(fields)
      if (Object.keys(fields).length === 0) setFormError(err.message)
    } finally {
      setSending(false)
    }
  }

  const field = (name) => ({ name, value: values[name], error: errors[name], onChange: setValue })

  return (
    // noValidate: our own messages show under each field instead of the browser's bubbles.
    <form onSubmit={handleSubmit} noValidate className="flex flex-col gap-4">
      <Field {...field('title')} label="Title" />
      <Field {...field('description')} label="Description" hint="optional" multiline rows={2} />
      <Field {...field('image_url')} label="Image URL" hint="optional" type="url" />
      <div className="flex flex-col gap-4 sm:flex-row">
        <Field
          {...field('cook_minutes')}
          label="Cooking minutes"
          hint="optional"
          inputMode="numeric"
        />
        <Field {...field('servings')} label="Servings" hint="optional" inputMode="numeric" />
      </div>
      <Field {...field('ingredients')} label="Ingredients" hint="one per line" multiline rows={6} />
      <Field {...field('steps')} label="Steps" hint="one per line" multiline rows={6} />

      <fieldset className="flex flex-col gap-2">
        <legend className="mb-1">
          Tags <span className="text-sm text-gray-500">(up to {MAX_TAGS})</span>
        </legend>
        <div className="flex flex-wrap gap-2">
          {allTags.map(({ id, name }) => {
            const on = tags.includes(name)
            return (
              <button
                key={id}
                type="button"
                aria-pressed={on}
                disabled={!on && tags.length >= MAX_TAGS}
                onClick={() => toggleTag(name)}
                className={`rounded-full border px-3 py-1 text-sm disabled:opacity-40 ${
                  on
                    ? 'border-amber-600 bg-amber-600 text-white'
                    : 'border-gray-300 hover:bg-gray-100'
                }`}
              >
                {name}
              </button>
            )
          })}
        </div>
        {errors.tags && <span className="text-sm text-red-600">{errors.tags}</span>}
      </fieldset>

      {formError && (
        <p role="alert" className="text-red-600">
          {formError}
        </p>
      )}
      <button
        type="submit"
        disabled={sending}
        className="self-start rounded bg-amber-600 px-4 py-2 text-white disabled:opacity-50"
      >
        {sending ? 'Saving…' : 'Save'}
      </button>
    </form>
  )
}

export default RecipeForm
