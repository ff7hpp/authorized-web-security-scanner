export function HomePage() {
  return (
    <main className="min-h-screen bg-slate-950 text-slate-100">
      <section className="mx-auto flex min-h-screen max-w-5xl flex-col justify-center px-6 py-16">
        <p className="text-sm font-medium uppercase tracking-[0.2em] text-cyan-300">
          Repository foundation
        </p>
        <h1 className="mt-4 text-4xl font-semibold tracking-normal sm:text-5xl">
          Authorized Web Security Scanner
        </h1>
        <p className="mt-6 max-w-2xl text-lg leading-8 text-slate-300">
          Initial application shell for a defensive scanner that will assess
          only authorized targets. Product workflows are planned and
          intentionally not implemented in this phase.
        </p>
      </section>
    </main>
  );
}
