# Requires the stack to be running locally
$tests = @(
  @{ algo_name="merge_sort"; code="def mergesort(a): pass"; recur=@{a=2;b=2;f="n"} },
  @{ algo_name="binary_search"; code="def binary_search(a,x): pass"; recur=@{a=1;b=2;f="1"} },
  @{ algo_name="two_loops"; code="for i in range(n):`n  for j in range(n):`n    pass"; recur=@{a=1;b=2;f="n^2"} }
)
$dir = Join-Path $HOME "Documents"
$i = 0
foreach ($t in $tests) {
  $i++
  $body = $t | ConvertTo-Json
  $resp = Invoke-RestMethod -Uri http://localhost:8080/analyze -Method Post -ContentType 'application/json' -Body $body
  Set-Content -Path (Join-Path $dir "report_$i.html") -Value $resp.render.html -Encoding UTF8
  "$($t.algo_name): $($resp.big_o) | elapsed_ms=$($resp.render.meta.elapsed_ms)"
}
