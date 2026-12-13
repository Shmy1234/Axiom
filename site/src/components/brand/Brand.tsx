import Link from "next/link";
import Image from "next/image";
export default function Brand() {
  return (
    <Link className="brand" href="/">
      <Image src="/brand/mark.svg" width={36} height={36} alt="" />
      Axiom
    </Link>
  );
}
