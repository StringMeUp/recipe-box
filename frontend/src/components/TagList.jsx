function TagList({ tags }) {
  if (tags.length === 0) return null
  return (
    <ul className="flex flex-wrap gap-1.5">
      {tags.map((tag) => (
        <li
          key={tag}
          className="rounded-full bg-peach px-2.5 py-0.5 text-xs font-semibold text-peach-dark"
        >
          {tag}
        </li>
      ))}
    </ul>
  )
}

export default TagList
