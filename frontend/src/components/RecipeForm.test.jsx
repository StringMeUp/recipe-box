import { fireEvent, render, screen } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { ApiError, getTags } from '../services/api.js'
import RecipeForm from './RecipeForm.jsx'

vi.mock('../services/api.js', async (importOriginal) => ({
  ...(await importOriginal()),
  getTags: vi.fn(),
}))

function type(label, value) {
  fireEvent.change(screen.getByLabelText(label), { target: { value } })
}

function save() {
  fireEvent.click(screen.getByRole('button', { name: 'Save' }))
}

async function renderForm(props = {}) {
  const onSubmit = props.onSubmit ?? vi.fn().mockResolvedValue()
  render(<RecipeForm onSubmit={onSubmit} {...props} />)
  await screen.findByRole('button', { name: 'Dessert' })
  return onSubmit
}

describe('RecipeForm', () => {
  beforeEach(() => {
    vi.resetAllMocks()
    getTags.mockResolvedValue(
      ['Breakfast', 'Main', 'Starter', 'Dessert'].map((name, index) => ({ id: index + 1, name })),
    )
  })

  it('shows errors under the fields and sends nothing', async () => {
    const onSubmit = await renderForm()
    type(/^Image URL/, 'ftp://example.com/a.jpg')
    type(/^Cooking minutes/, '0')

    save()

    expect(screen.getByLabelText(/^Title/)).toHaveAccessibleDescription('Title is required.')
    expect(screen.getByLabelText(/^Image URL/)).toHaveAccessibleDescription(
      'Image URL must start with http:// or https://.',
    )
    expect(screen.getByLabelText(/^Cooking minutes/)).toHaveAccessibleDescription(
      'Cooking time must be a whole number from 1 to 1440.',
    )
    expect(screen.getByText('Add at least one ingredient.')).toBeInTheDocument()
    expect(screen.getByText('Add at least one step.')).toBeInTheDocument()
    expect(screen.queryByText(/^Servings must/)).not.toBeInTheDocument()
    expect(onSubmit).not.toHaveBeenCalled()
  })

  it('sends a valid form with numbers as numbers, blanks as null and the chosen tags', async () => {
    const onSubmit = await renderForm()
    type(/^Title/, '  Pancakes ')
    type(/^Cooking minutes/, '20')
    type(/^Ingredients/, '2 eggs\n200 g flour')
    type(/^Steps/, 'Mix.\nFry.')
    fireEvent.click(screen.getByRole('button', { name: 'Breakfast' }))
    fireEvent.click(screen.getByRole('button', { name: 'Dessert' }))

    save()

    expect(onSubmit).toHaveBeenCalledExactlyOnceWith({
      title: 'Pancakes',
      description: null,
      image_url: null,
      video_url: null,
      source_url: null,
      cook_minutes: 20,
      servings: null,
      ingredients: '2 eggs\n200 g flour',
      steps: 'Mix.\nFry.',
      tags: ['Breakfast', 'Dessert'],
    })
  })

  it('starts with the values of the recipe it edits', async () => {
    await renderForm({
      recipe: {
        title: 'Soup',
        description: null,
        image_url: 'https://example.com/s.jpg',
        video_url: 'https://youtu.be/4aZr5hZXP_s',
        source_url: null,
        cook_minutes: 30,
        servings: 2,
        ingredients: 'Water',
        steps: 'Boil.',
        tags: ['Starter'],
      },
    })

    expect(screen.getByLabelText(/^Title/)).toHaveValue('Soup')
    expect(screen.getByLabelText(/^Description/)).toHaveValue('')
    expect(screen.getByLabelText(/^Servings/)).toHaveValue('2')
    expect(screen.getByLabelText(/^YouTube video/)).toHaveValue('https://youtu.be/4aZr5hZXP_s')
    expect(screen.getByLabelText(/^Original recipe URL/)).toHaveValue('')
    expect(screen.getByRole('button', { name: 'Starter' })).toHaveAttribute('aria-pressed', 'true')
  })

  it('refuses a video link that is not a YouTube video, and a source that is not http', async () => {
    const onSubmit = await renderForm()
    type(/^Title/, 'Pancakes')
    type(/^Ingredients/, 'eggs')
    type(/^Steps/, 'Fry.')
    type(/^YouTube video/, 'https://vimeo.com/76979871')
    type(/^Original recipe URL/, 'example.com/pancakes')

    save()

    expect(screen.getByLabelText(/^YouTube video/)).toHaveAccessibleDescription(
      'Use a YouTube video link: youtube.com/watch?v=… or youtu.be/…',
    )
    expect(screen.getByLabelText(/^Original recipe URL/)).toHaveAccessibleDescription(
      'Original recipe URL must start with http:// or https://.',
    )
    expect(onSubmit).not.toHaveBeenCalled()
  })

  it('sends the video and source links, trimmed', async () => {
    const onSubmit = await renderForm()
    type(/^Title/, 'Pancakes')
    type(/^Ingredients/, 'eggs')
    type(/^Steps/, 'Fry.')
    type(/^YouTube video/, ' https://www.youtube.com/watch?v=4aZr5hZXP_s ')
    type(/^Original recipe URL/, 'https://example.com/pancakes')

    save()

    expect(onSubmit).toHaveBeenCalledExactlyOnceWith(
      expect.objectContaining({
        video_url: 'https://www.youtube.com/watch?v=4aZr5hZXP_s',
        source_url: 'https://example.com/pancakes',
      }),
    )
  })

  it('lets no more than three tags be chosen', async () => {
    await renderForm()
    for (const name of ['Breakfast', 'Main', 'Starter']) {
      fireEvent.click(screen.getByRole('button', { name }))
    }

    expect(screen.getByRole('button', { name: 'Dessert' })).toBeDisabled()
    fireEvent.click(screen.getByRole('button', { name: 'Main' }))
    expect(screen.getByRole('button', { name: 'Dessert' })).toBeEnabled()
  })

  it("shows the server's field errors at the field, and other errors above Save", async () => {
    const onSubmit = vi
      .fn()
      .mockRejectedValueOnce(
        new ApiError(422, 'Please check the form and try again.', { title: 'Too long' }),
      )
      .mockRejectedValueOnce(new ApiError(403, 'You can only change your own recipes'))
    await renderForm({ onSubmit })
    type(/^Title/, 'Pancakes')
    type(/^Ingredients/, 'Eggs')
    type(/^Steps/, 'Fry.')

    save()
    expect(await screen.findByText('Too long')).toBeInTheDocument()
    expect(screen.getByLabelText(/^Title/)).toHaveAccessibleDescription('Too long')

    save()
    expect(await screen.findByRole('alert')).toHaveTextContent(
      'You can only change your own recipes',
    )
    expect(screen.queryByText('Too long')).not.toBeInTheDocument()
  })
})
