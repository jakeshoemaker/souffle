import { createFileRoute } from "@tanstack/react-router";
import { recipesQueryOptions, useRecipes } from "#/hooks/use-recipes";

export const Route = createFileRoute("/")({
  loader: ({ context }) =>
    context.queryClient.ensureQueryData(recipesQueryOptions()),
  component: Home,
});

function Home() {
  const { isPending, error, data } = useRecipes();

  if (isPending) return <div> Loading... </div>;
  if (error) return <div> error! </div>;

  const recipes = data?.items ?? [];

  return (
    <div className="p-8">
      <h1 className="text-4xl font-bold">Recipes</h1>
      {recipes.length === 0 ? (
        <p className="mt-4 text-lg">No recipes yet.</p>
      ) : (
        <ul className="mt-6 space-y-3">
          {recipes.map((recipe) => (
            <li key={recipe.id} className="text-lg">
              {recipe.title}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
