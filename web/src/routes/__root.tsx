import { TanStackDevtools } from "@tanstack/react-devtools";
import type { QueryClient } from "@tanstack/react-query";
import {
	createRootRouteWithContext,
	HeadContent,
	Scripts,
} from "@tanstack/react-router";
import { TanStackRouterDevtoolsPanel } from "@tanstack/react-router-devtools";
// WorkOS is intentionally not wired into the root tree yet.
// Uncomment this when auth setup starts.
// import WorkOSProvider from '../integrations/workos/provider'
import { AppHeader } from "#/components/app-header.tsx";
import PostHogProvider from "../integrations/posthog/provider";
import TanStackQueryDevtools from "../integrations/tanstack-query/devtools";
import appCss from "../styles.css?url";

interface MyRouterContext {
	queryClient: QueryClient;
}

export const Route = createRootRouteWithContext<MyRouterContext>()({
	head: () => ({
		meta: [
			{
				charSet: "utf-8",
			},
			{
				name: "viewport",
				content: "width=device-width, initial-scale=1",
			},
			{
				title: "Souffle",
			},
		],
		links: [
			{
				rel: "stylesheet",
				href: "https://fontlibrary.org//face/chicagoflf",
				media: "screen",
			},
			{
				rel: "stylesheet",
				href: appCss,
			},
		],
	}),
	shellComponent: RootDocument,
});

function RootDocument({ children }: { children: React.ReactNode }) {
	return (
		<html lang="en">
			<head>
				<HeadContent />
			</head>
			<body>
				{/* <WorkOSProvider> */}
				<PostHogProvider>
					<AppHeader />
					<main className="min-h-screen pt-24 sm:pt-28">{children}</main>
					<TanStackDevtools
						config={{
							position: "bottom-right",
						}}
						plugins={[
							{
								name: "Tanstack Router",
								render: <TanStackRouterDevtoolsPanel />,
							},
							TanStackQueryDevtools,
						]}
					/>
				</PostHogProvider>
				{/* </WorkOSProvider> */}
				<Scripts />
			</body>
		</html>
	);
}
