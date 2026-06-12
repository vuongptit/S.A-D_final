import type { ButtonHTMLAttributes, ComponentPropsWithoutRef } from "react";
import { Link } from "react-router-dom";
import { cn } from "../../lib/cn";

type ButtonVariant = "primary" | "secondary" | "ghost";

type ButtonProps = ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: ButtonVariant;
};

type LinkButtonProps = ComponentPropsWithoutRef<typeof Link> & {
  variant?: ButtonVariant;
  className?: string;
};

export function Button({
  variant = "primary",
  className,
  ...props
}: ButtonProps) {
  const base =
    "inline-flex min-h-10 items-center justify-center gap-2 rounded-lg px-4 py-2 text-sm font-semibold transition focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-secondary disabled:cursor-not-allowed disabled:opacity-60";
  const variants = {
    primary: "bg-secondary text-white shadow-sm hover:bg-neutral-800",
    secondary: "bg-primary text-secondary shadow-sm hover:bg-yellow-300",
    ghost: "bg-transparent text-secondary hover:bg-neutral-100",
  };

  return (
    <button className={cn(base, variants[variant], className)} {...props} />
  );
}

export function LinkButton({
  variant = "primary",
  className,
  ...props
}: LinkButtonProps) {
  const base =
    "inline-flex min-h-10 items-center justify-center gap-2 rounded-lg px-4 py-2 text-sm font-semibold transition focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-secondary";
  const variants = {
    primary: "bg-secondary text-white shadow-sm hover:bg-neutral-800",
    secondary: "bg-primary text-secondary shadow-sm hover:bg-yellow-300",
    ghost: "bg-transparent text-secondary hover:bg-neutral-100",
  };

  return <Link className={cn(base, variants[variant], className)} {...props} />;
}
