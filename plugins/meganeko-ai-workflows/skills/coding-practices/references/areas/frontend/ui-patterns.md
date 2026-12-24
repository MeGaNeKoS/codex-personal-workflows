# Frontend UI Patterns

Use when a change adds or alters interaction states, popups and anything else that opens, forms and mutations, or tables and other data views.

## Interaction States

- Show loading, refreshing, empty, no-results, failed, retryable, permission denied, unavailable, not configured, disabled with reason, validation failed, stale data, partial data, and pending mutation states close to affected content.
- Do not rely on toast-only feedback for important outcomes.
- Keep disabled states understandable when the reason affects user action: name the reason beside the control.
- Preserve layout stability when entering loading or error states.
- Keep the user's context through cancel, failure, and retry: the screen, scroll position, and entered input stay where they were, and the recovery action sits beside the failure.

## Popups And Anything That Opens

Covers menus, dropdowns, tooltips, popovers, dialogs, drawers, and side panels.

- The first painted frame has the final place and size. Show and place it in the same task. When a script places it after an asynchronous event, such as `toggle`, keep it `visibility: hidden` until it is placed.
- Content that loads after opening changes nothing about the frame: give the popup a fixed height with its own scroll area, or reserve the final height from the start.
- Reduced motion means no transition: `transition: none`, `animation-duration: 0s`, `animation-delay: 0s`. Never a tiny duration such as `0.01ms`. The initial `transition-property` is `all`, so any duration above zero on `*` also animates `left` and `top`, and a popup placed by script is painted at the top left corner for one frame.

## Forms And Mutations

- Choose each input by the job, the data type, how often the field is used, whether its choices are known, and the risk of a wrong value. When the choices are known, show them.
- The pointer path completes the common task on its own, with an equivalent keyboard path. Typing is for original content or optional precision; never make the user recall syntax, IDs, units, or conversions.
- Pick the control by data type: a stepper or picker for quantities and dates, a searchable list for many values, checkboxes for several, radios for one, and a toggle for a state that takes effect at once.
- Offer sensible editable defaults, then recent and preset choices. Example: a time range offers "Last 15 minutes" as one click, a custom duration is a quantity plus a unit, and a fixed range is a calendar plus start and end times.
- Put expert syntax and paste behind progressive disclosure. Never offer two inputs for the same value.
- Make validation specific and field-level where possible.
- Preserve user input after failed submission.
- Separate validation errors from permission, conflict, and server failures.
- Give an action with consequences an explicit verb ("Delete report", not "OK"), and pair it with a confirmation that states the consequence or with an undo. Confirm destructive, irreversible, security-sensitive, or audit-sensitive actions.
- Keep submit buttons stable during loading; do not shift layout when showing errors.

## Tables And Data Views

- Use real table semantics for tabular data.
- Keep headers visible or easily recoverable for large tables.
- Make sorting, filtering, pagination, and selected state explicit.
- Support empty, loading, failed, and permission-denied table states.
- Avoid cramming all fields into mobile tables; provide row summaries and detail views.
- Keep row actions keyboard accessible and discoverable.
- Use server-side pagination/filtering for large datasets unless client-side behavior is explicitly required.

## Accessibility Checks

Accessibility rules are owned by [Accessibility](./accessibility-diagnostics.md). **Also load:** that file when a change adds or modifies a control, a form, a dialog, or color that carries meaning.

## Verification

- The runtime walk, with its viewports, pointer and keyboard passes, console check, overflow check, and loading, empty, and error states, is owned by the [frontend-delivery workflow](../../../../frontend-delivery/SKILL.md). Every state the change touches appears on screen in that walk.
