import { render, screen, fireEvent } from "@testing-library/react";
import { describe, it, expect, vi } from "vitest";
import InputScreen from "./InputScreen";
import type { TduName } from "../lib/types";

const ZIP_TDU_MAP: Record<string, TduName> = {
  "77002": "CenterPoint",
  "75201": "Oncor",
};

describe("InputScreen", () => {
  it("renders ZIP input", () => {
    render(<InputScreen zipTduMap={ZIP_TDU_MAP} onSubmit={vi.fn()} />);
    expect(screen.getByPlaceholderText(/zip code/i)).toBeInTheDocument();
  });

  it("shows TDU name after valid ZIP entry", () => {
    render(<InputScreen zipTduMap={ZIP_TDU_MAP} onSubmit={vi.fn()} />);
    fireEvent.change(screen.getByPlaceholderText(/zip code/i), {
      target: { value: "77002" },
    });
    expect(screen.getByText(/CenterPoint/)).toBeInTheDocument();
  });

  it("shows error for unknown ZIP", () => {
    render(<InputScreen zipTduMap={ZIP_TDU_MAP} onSubmit={vi.fn()} />);
    fireEvent.change(screen.getByPlaceholderText(/zip code/i), {
      target: { value: "99999" },
    });
    expect(screen.getByText(/not found/i)).toBeInTheDocument();
  });

  it("renders usage profile options", () => {
    render(<InputScreen zipTduMap={ZIP_TDU_MAP} onSubmit={vi.fn()} />);
    expect(screen.getByText(/small apartment/i)).toBeInTheDocument();
    expect(screen.getByText(/medium home/i)).toBeInTheDocument();
    expect(screen.getByText(/large home/i)).toBeInTheDocument();
    expect(screen.getByText(/custom/i)).toBeInTheDocument();
  });

  it("calls onSubmit with zip, tdu, and annual_kwh for quick profile", () => {
    const onSubmit = vi.fn();
    render(<InputScreen zipTduMap={ZIP_TDU_MAP} onSubmit={onSubmit} />);
    fireEvent.change(screen.getByPlaceholderText(/zip code/i), {
      target: { value: "75201" },
    });
    fireEvent.click(screen.getByText(/medium home/i));
    fireEvent.click(screen.getByRole("button", { name: /compare plans/i }));
    expect(onSubmit).toHaveBeenCalledWith({
      zip: "75201",
      tdu: "Oncor",
      annual_kwh: 9000,
    });
  });

  it("disables submit button when ZIP has no TDU", () => {
    render(<InputScreen zipTduMap={ZIP_TDU_MAP} onSubmit={vi.fn()} />);
    fireEvent.change(screen.getByPlaceholderText(/zip code/i), {
      target: { value: "99999" },
    });
    expect(screen.getByRole("button", { name: /compare plans/i })).toBeDisabled();
  });
});
