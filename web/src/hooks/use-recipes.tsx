import { useQuery } from "@tanstack/react-query";

import { listRecipesOptions } from "#/api/@tanstack/react-query.gen";
import type { ListRecipesData } from "#/api/types.gen";

export type UseRecipesOptions = NonNullable<ListRecipesData["query"]>;

export const recipesQueryOptions = (options?: UseRecipesOptions) =>
	listRecipesOptions({
		query: options,
	});

export const useRecipes = (options?: UseRecipesOptions) => {
	return useQuery(recipesQueryOptions(options));
};
