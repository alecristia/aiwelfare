-- Markdown output drops the section numbers that cross-references ("Section 3.3") point to.
-- For Markdown only, write the number into each heading, and an anchor so the links work.
local counts = {}

function Header(h)
  if not FORMAT:match("gfm") and not FORMAT:match("commonmark") and not FORMAT:match("markdown") then
    return nil
  end
  if h.classes:includes("unnumbered") or h.level < 2 then
    return nil
  end
  local depth = h.level - 1 -- "##" is the top level: "#" is the title
  counts[depth] = (counts[depth] or 0) + 1
  for d = depth + 1, #counts do
    counts[d] = 0
  end
  local number = {}
  for d = 1, depth do
    number[d] = tostring(counts[d] or 0)
  end
  h.content:insert(1, pandoc.Space())
  h.content:insert(1, pandoc.Str(table.concat(number, ".")))
  if h.identifier:match("^sec%-") then
    return { pandoc.RawBlock("html", '<a id="' .. h.identifier .. '"></a>'), h }
  end
  return h
end
