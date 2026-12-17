function Table(t)
  local n = #t.colspecs
  for i = 1, n do
    local w = 1 / n
    if n >= 4 then
      if i == 1 then w = 0.24 else w = 0.76 / (n - 1) end
    end
    t.colspecs[i] = {t.colspecs[i][1], w}
  end
  return t
end
