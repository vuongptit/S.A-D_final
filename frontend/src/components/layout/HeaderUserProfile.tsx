import { User } from "lucide-react";
import { Link } from "react-router-dom";

interface HeaderUserProfileProps {
  user: {
    full_name: string;
    role: string;
  };
}

export function HeaderUserProfile({ user }: HeaderUserProfileProps) {
  return (
    <Link
      to="/profile"
      className="hidden items-center rounded-lg bg-neutral-100 px-3 py-2 text-xs font-semibold text-neutral-800 transition hover:bg-neutral-200 sm:flex"
    >
      <span className="mr-2 inline-flex h-6 w-6 items-center justify-center rounded-full bg-secondary text-white">
        <User className="h-4 w-4" />
      </span>
      {user.full_name} · {user.role}
    </Link>
  );
}
