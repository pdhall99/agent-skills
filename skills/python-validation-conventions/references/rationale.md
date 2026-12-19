# Rationale

The reasons for the main design choices in the validation conventions.

**Why names come from signatures.** Earlier drafts defined verbs by intent ("unsurprising conversion", "already represents the concept"), and two reasonable people could classify the same function differently.
Signatures are objective, and by A1–A2 they are already the documented contract, so deriving the verb from them makes naming reviewable.

**Why `require_` for every single-value check.** Returning the value is strictly more useful than returning `None`, because it allows `self.limit = require_positive(limit, name="limit")`.
Having both `validate_positive` and `require_positive` would mean two names for one rule.
With this convention, `validate_` signals something structurally different: a relationship, or a check with no accurate static type.

**Why `validate_real` is the exception.** `numbers.Real` and the static numeric hierarchy are modelled differently by type checkers.
A `require_real` would need a return annotation that is either false (`float`) or useless (`object`).
A `None` return promises nothing, and nothing is exactly what can be promised.

**Why scalar aliases count as their canonical type in step 5.** Typing already treats `int` as acceptable where `float` is expected, and step 5 relies on that.
NumPy scalars are the same kind of value in a different container.
If aliases counted as unions, every numeric boundary would become `coerce_`, and the name would no longer distinguish canonicalising one kind of value from accepting different representations (a `str`, a `timedelta`).
Only the two declared aliases get this treatment, so it is not a loophole for arbitrary unions.
One cost: for users without NumPy installed, type checkers resolve the NumPy half of an alias to `Any`, so those parameters are checked permissively.
That is accepted.

**Why annotations mean promises.** In a Pydantic model, a field annotation describes the validated *state*, and the framework may coerce broader raw input to reach it.
An ordinary function has no such preprocessing layer, so its parameter annotation is best read as the caller-facing input contract.
Accepting broader input is then an explicit, visible choice: a union annotation and a `coerce_` name.

**Why no `None` handling in helpers.** Optional-ness belongs to a particular parameter of a particular function, not to the concept.
`coerce_timeout(None)` would force every caller to share one meaning of "no timeout."

**Why built-in exceptions only.** Callers already know to catch `TypeError` and `ValueError`.
A custom hierarchy becomes worthwhile only when errors must carry structured fields or be collected, and that is out of scope for these helpers.

**Why tiers.** Generic helpers compose into domain helpers.
Without a stated tier, it is unclear which helpers must defend against arbitrary input, and bool or NaN checks end up scattered and inconsistent.

**Prior art.** C1 follows the `attrs` order of converter then validator, with a type-domain check in front.
Steps 6–8 correspond to Rust's `FromStr` (for `parse_`), `From` (for infallible `to_`) and `TryFrom` (for `coerce_`).
D1 comes from design by contract: invariants belong to the type, not to repeated checks.
