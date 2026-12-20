# Frontend Visual Quality

Use this reference when a change defines or alters layout structure, sizing, density, responsive behavior, or visual hierarchy. It owns design-time layout rules. Reported visual defects are diagnosed through [Layout Diagnostics](./layout-diagnostics.md); styling-system choice belongs to [Styling](./styling.md).

## Sizing And Responsive Structure

- Define stable dimensions for repeated UI elements such as tables, toolbars, boards, tiles, panels, and counters.
- Use responsive constraints such as grid tracks, `minmax`, spacing clamps, aspect ratios, and container-aware layout rules.
- Do not scale font size directly with viewport width.
- Ensure text fits its container at mobile and desktop widths.
- Prevent overlap between navigation, headers, toolbars, content, and overlays.
- Prefer scrolling regions only when the scroll boundary is obvious and keyboard reachable.
- For narrow screens, convert dense horizontal layouts into stacked sections, priority columns, drawers, or summary/detail flows.

```text
Wrong: font-size: 4vw
       text is unreadable at 320px and absurd at 2560px

Right: font-size: clamp(1rem, 0.9rem + 0.4vw, 1.25rem)
       bounded at both ends, scales in the middle
```

## Density And Hierarchy

- Start from what the operator is trying to do: remove what does not serve that task, then group and place what remains by workflow order and information priority.
- Match visual density to the task and audience. Operational interfaces stay dense, scannable, and predictable.
- Keep the user's place: when a panel, drawer, or result opens, the element that owns scrolling stays obvious and the content behind it stays reachable.
- Use restrained color and reserve strong color for status, risk, and action.
- Keep typography hierarchy clear without oversized headings inside compact UI.
- Avoid a box around every element, repeated cards, nested cards, chrome inside chrome, decorative background effects, and marketing-style composition inside task surfaces.
- Use icons for recognizable actions, and labels when ambiguity would slow users down.

## Controls, Menus, And Surfaces

- A control's visual treatment comes from its role and context, not its HTML tag. A form control, a tab, a list row, a menu command, and a primary action may all be buttons in markup; none of them shares one blanket button look.
- Rank actions explicitly: one primary action per surface carries the strongest weight; secondary, quiet, and contextual actions drop fill, outline, and weight in turn.
- Avoid stacked call-to-action buttons, and unneeded visual weight in menus, tables, dialogs, toolbars, and dense panels.
- A menu is one surface of plain, aligned rows: regular-weight text, consistent spacing, a restrained border and elevation, and a separator only between meaningful groups.
- A menu row is highlighted on hover or keyboard focus. It has no persistent fill, border, shadow, rounded-button shape, or heavy weight of its own.
- Active, focus, disabled, selected, and destructive states stay unambiguous and accessible: each reads differently from rest and from the others, without relying on color alone. Semantics are owned by [Accessibility](./accessibility-diagnostics.md).
- When the fix is styling, keep the available actions and their order.

## Page Composition

- Start from one continuous work surface. Build hierarchy first with whitespace, alignment, type size and weight, and subtle tonal steps, before adding borders or containers.
- A chart, a table, a toolbar, a title, and a selected-item inspector do not each need their own card or thick border. Separate regions with spacing, and use one restrained divider where a boundary is needed.
- Group commands with spacing. Keep secondary actions quiet. Give primary actions, editable controls, selection, focus, and important state the contrast they need.
- Do not fix blockiness by rounding every rectangle, flattening necessary input affordances, shrinking hit targets, or washing out text.
- When restyling, keep each command's meaning, availability, and order.
- Keep the product's own identity, built from general principles. Do not imitate another product's UI.

## Relationship To Design Work

This reference owns the structural rules a change must satisfy. Product framing, interaction design, visual identity, and runtime visual verification belong to the active frontend-delivery workflow. When the two disagree on a factual claim about current behavior, resolve it through source, configuration, tests, or runtime rather than preference.
