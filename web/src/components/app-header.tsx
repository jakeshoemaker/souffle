import { GithubIcon, Search } from "lucide-react";
import { Link } from "@tanstack/react-router";
import { Button } from "#/components/ui/button.tsx";
import { Card } from "#/components/ui/card.tsx";
import { Input } from "#/components/ui/input.tsx";
import {
	NavigationMenu,
	NavigationMenuItem,
	NavigationMenuLink,
	NavigationMenuList,
} from "#/components/ui/navigation-menu.tsx";
import { cn } from "#/lib/utils.ts";

const NAV_ITEMS = [
	{ href: "/recipes", label: "recipes" },
	{ href: "/planner", label: "meal planner" },
] as const;

const navLinkClassName =
	"group relative rounded-full bg-transparent px-4 py-2 font-medium text-foreground/70 text-sm transition-colors hover:bg-transparent hover:text-foreground focus:bg-transparent focus:text-foreground";

function AppHeader() {
	return (
		<header className="pointer-events-none fixed inset-x-0 top-4 z-50 px-3 font-chicago sm:top-6">
			<div className="mx-auto max-w-[82rem]">
				<Card className="pointer-events-auto flex-row items-center gap-3 rounded-[1.35rem] border-stone-200/90 bg-background/86 px-4 py-2 shadow-[0_24px_80px_-48px_rgba(86,58,31,0.4)] ring-1 ring-white/90 backdrop-blur-2xl sm:gap-6 sm:px-5">
					<BrandLink />
					<PrimaryNavigation />
					<RecipeSearch />
					<HeaderActions />
				</Card>
			</div>
		</header>
	);
}

function BrandLink() {
	return (
		<Button
			asChild
			variant="ghost"
			className="h-11 shrink-0 rounded-xl px-2.5 text-2xl tracking-tight hover:bg-primary/10 sm:px-3"
		>
			<Link to="/" aria-label="Souffle home">
				<span className="font-bold">Souffle</span>
			</Link>
		</Button>
	);
}

function PrimaryNavigation() {
	return (
		<NavigationMenu viewport={false} className="hidden flex-none md:flex">
			<NavigationMenuList className="gap-1">
				{NAV_ITEMS.map((item) => (
					<NavigationMenuItem key={item.href}>
						<NavigationMenuLink asChild className={navLinkClassName}>
							<a href={item.href}>{item.label}</a>
						</NavigationMenuLink>
					</NavigationMenuItem>
				))}
			</NavigationMenuList>
		</NavigationMenu>
	);
}

function RecipeSearch() {
	return (
		<form
			className="relative mx-auto hidden min-w-72 max-w-xl flex-1 lg:block"
			action="/recipes"
		>
			<label className="sr-only" htmlFor="global-recipe-search">
				Find a recipe
			</label>
			<Input
				id="global-recipe-search"
				name="q"
				placeholder="search the cookbook"
				className="h-11 rounded-xl border-stone-300/80 bg-white/72 pr-11 pl-5 text-base shadow-inner shadow-stone-200/50 placeholder:text-foreground/42 focus-visible:border-primary/60 focus-visible:ring-primary/20"
			/>
			<Search className="-translate-y-1/2 pointer-events-none absolute top-1/2 right-4 size-5 text-foreground/70" />
		</form>
	);
}

function HeaderActions() {
	return (
		<div className="ml-auto flex shrink-0 items-center gap-1 sm:gap-2">
			<IconAction className="lg:hidden" href="/recipes" label="Search recipes">
				<Search />
			</IconAction>
			<IconAction href="https://github.com" label="Open GitHub" external>
				<GithubIcon />
			</IconAction>
			<Button
				asChild
				variant="outline"
				className="h-11 rounded-xl border-stone-300/80 bg-white/65 px-4 font-medium shadow-none hover:bg-white sm:px-5"
			>
				<a href="/login">login</a>
			</Button>
		</div>
	);
}

function IconAction({
	children,
	className,
	external = false,
	href,
	label,
}: {
	children: React.ReactNode;
	className?: string;
	external?: boolean;
	href: string;
	label: string;
}) {
	return (
		<Button
			asChild
			variant="ghost"
			size="icon"
			className={cn(
				"size-11 rounded-full text-foreground/75 hover:bg-primary/10 hover:text-foreground",
				className,
			)}
		>
			<a
				href={href}
				aria-label={label}
				target={external ? "_blank" : undefined}
				rel={external ? "noreferrer" : undefined}
			>
				{children}
			</a>
		</Button>
	);
}

export { AppHeader };
