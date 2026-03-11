"use client";

/**
 * Property panel — edit selected component's config.
 * Placeholder: will read from zustand store.
 */
export function PropertyPanel() {
  return (
    <aside className="w-72 border-r p-4">
      <h2 className="text-lg font-semibold mb-4">Properties</h2>
      <p className="text-sm text-gray-500">Select a component to edit properties.</p>
    </aside>
  );
}
