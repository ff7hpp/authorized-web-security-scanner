import { render, screen } from "@testing-library/react";

import { HomePage } from "./HomePage";

describe("HomePage", () => {
  it("renders the initial application shell", () => {
    render(<HomePage />);

    expect(
      screen.getByRole("heading", { name: /authorized web security scanner/i }),
    ).toBeVisible();
    expect(screen.getByText(/repository foundation/i)).toBeVisible();
  });
});
