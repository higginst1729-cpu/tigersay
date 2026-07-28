class Tigersay < Formula
  desc "Cowsay reimplementation for tigers"
  homepage "https://github.com/higginst1729-cpu/tigersay"
  url "https://github.com/higginst1729-cpu/tigersay/archive/refs/tags/v0.1.1.tar.gz"
  sha256 "8e07cbffff360bb525b3fa1eaef5941e8232ac33e51032bcfebd0aadd7617b09"
  license "GPL-3.0-or-later"

  depends_on "python@3.14"

  def install
    # --without-shared-cache: setup.py's shared-cache dir defaults to
    # /var/cache/tigersay unconditionally (it doesn't start with /usr, so
    # --prefix never rewrites it) and requires root to create, which breaks
    # an unprivileged Homebrew build.
    system "./setup.py", "--freedom=partial", "--without-info", "--without-man",
           "--without-shared-cache", "--prefix=#{prefix}", "install"
  end

  test do
    assert_match "standing", shell_output("#{bin}/tigersay -l")
    assert_match "Partay", pipe_output("#{bin}/tigersay -f standing", "Partay!~\n")
  end
end
