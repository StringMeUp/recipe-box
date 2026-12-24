function TagList({ tags }) {
  if (tags.length === 0) return null
  return (
    <ul className="flex flex-wrap gap-1">
      {tags.map((tag) => (
        <li key={tag} className="rounded-full bg-amber-100 px-2 py-0.5 text-xs text-amber-800">
          {tag}
        </li>
      ))}
    </ul>
  )
}

export default TagList
