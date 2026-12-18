import Lake
open Lake DSL

package «masterielle»

require mathlib from git
  "https://github.com/leanprover-community/mathlib4.git" @ "v4.14.0"

@[default_target]
lean_lib «Masterielle»
