require "json"
require "radix"
require "nope/unknown"
require "./kucuk/*"

class String
  def shout
    upcase
  end
end

module Kucuk
  # rescue in a comment is not code
  TEXT = "raise Foo and rescue"

  def self.run
    names = ARGV
    names.sort!
    raise Failure.new("#{names.first!}") if names.empty?
  rescue ex : Failure
    puts ex
  end
end
