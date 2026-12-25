// Tests the JavaScript inside n8n's "To import body" Code node (step 10.2),
// taken from the exported workflow, so it checks the code n8n really runs.
import { describe, expect, it } from 'vitest'
import workflow from '../../n8n/import-recipes.json'

const codeOf = (name) => workflow.nodes.find((node) => node.name === name).parameters.jsCode
const code = codeOf('To import body')

// n8n gives a Code node `$input`; here a fake one with the given TheMealDB answers.
function runNode(meals) {
  const $input = { all: () => meals.map((meal) => ({ json: { meals: [meal] } })) }
  return new Function('$input', code)($input).map((item) => item.json)
}

const meal = {
  idMeal: '52772',
  strMeal: 'Teriyaki Chicken Casserole',
  strCategory: 'Chicken',
  strInstructions: 'Preheat oven to 350F.\r\n\r\nBake for 35 minutes.',
  strMealThumb: 'https://www.themealdb.com/images/media/meals/wvpsxx1468256321.jpg',
  strYoutube: 'https://www.youtube.com/watch?v=4aZr5hZXP_s',
  strSource: ' https://www.allrecipes.com/recipe/teriyaki-chicken-casserole ',
  strIngredient1: 'soy sauce',
  strMeasure1: '3/4 cup',
  strIngredient2: '',
  strMeasure2: ' ',
}

describe('the import workflow\'s "To import body" node', () => {
  it('maps the video and the source link', () => {
    const [body] = runNode([meal])

    expect(body.video_url).toBe('https://www.youtube.com/watch?v=4aZr5hZXP_s')
    expect(body.source_url).toBe('https://www.allrecipes.com/recipe/teriyaki-chicken-casserole')
    // The rest of the mapping still works.
    expect(body).toMatchObject({
      external_id: '52772',
      title: 'Teriyaki Chicken Casserole',
      ingredients: '3/4 cup soy sauce',
      steps: 'Preheat oven to 350F.\nBake for 35 minutes.',
      tags: ['Main'],
    })
  })

  it('turns empty or missing links into null', () => {
    const [empty, missing] = runNode([
      { ...meal, strYoutube: '', strSource: '  ' },
      { ...meal, strYoutube: null, strSource: undefined },
    ])

    expect([empty.video_url, empty.source_url]).toEqual([null, null])
    expect([missing.video_url, missing.source_url]).toEqual([null, null])
  })
})

describe('the import workflow\'s "Keep playable video" node', () => {
  const keepCode = codeOf('Keep playable video')

  // checks: what "Check video" (YouTube's oEmbed) answered for each recipe, in order.
  // n8n's $('To import body') gives the recipes that node made.
  function runKeep(bodies, checks) {
    const $ = (name) => {
      expect(name).toBe('To import body')
      return { all: () => bodies.map((json) => ({ json })) }
    }
    const $input = { all: () => checks.map((json) => ({ json })) }
    return new Function('$input', '$', keepCode)($input, $).map((item) => item.json)
  }

  const body = (title) => ({ title, video_url: `https://youtu.be/${title.padEnd(11, 'x')}` })

  it('keeps a video YouTube lets other websites play, and drops any other', () => {
    const result = runKeep(
      [body('playable'), body('blocked'), body('gone'), body('offline')],
      [
        { statusCode: 200, body: { title: 'A video' } },
        { statusCode: 401, body: 'Unauthorized' }, // the owner turned embedding off
        { statusCode: 404, body: 'Not Found' },
        { error: { message: 'getaddrinfo EAI_AGAIN www.youtube.com' } }, // no answer
      ],
    )

    expect(result.map((recipe) => recipe.title)).toEqual(['playable', 'blocked', 'gone', 'offline'])
    expect(result.map((recipe) => recipe.video_url)).toEqual([
      'https://youtu.be/playablexxx',
      null,
      null,
      null,
    ])
  })
})
