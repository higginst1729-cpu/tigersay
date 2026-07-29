class Tigersay < Formula
  desc "Cowsay reimplementation for tigers"
  homepage "https://github.com/higginst1729-cpu/tigersay"
  url "https://github.com/higginst1729-cpu/tigersay/archive/refs/tags/v0.1.2.tar.gz"
  sha256 "f35000bd83d613f41fab8001f706e13825696df2bf5aee4823473ee5e8ec3aab"
  license "GPL-3.0-or-later"

  depends_on "python@3.14"

  def install
    # --without-shared-cache: setup.py's shared-cache dir defaults to
    # /var/cache/tigersay unconditionally (it doesn't start with /usr, so
    # --prefix never rewrites it) and requires root to create, which breaks
    # an unprivileged Homebrew build.
    #
    # --with-custom-env-python=python3: without this, setup.py shells out to
    # `env python --version` on the *build* machine to decide whether to
    # write "#!/usr/bin/env python" or "...python3" into the installed
    # scripts. That's a build-time guess about the install-time/test-time
    # PATH, and it's wrong precisely in Homebrew's own sandboxed `brew test`
    # environment (no bare `python` on PATH, only `python3`), which is what
    # `brew test tigersay` actually caught: "env: python: No such file or
    # directory". Pin it explicitly so the bottle doesn't depend on what a
    # bare `python` happens to resolve to on whichever machine builds it.
    system "./setup.py", "--freedom=partial", "--without-info", "--without-man",
           "--without-shared-cache", "--with-custom-env-python=python3",
           "--prefix=#{prefix}", "install"
  end

  test do
    assert_match "standing", shell_output("#{bin}/tigersay -l")
    assert_match "Partay", pipe_output("#{bin}/tigersay -f standing", "Partay!~\n")
  end
end
