# Method calls: Fibonacci without a cache.
module Calls
  def self.fib(n : Int32) : Int32
    n < 2 ? n : fib(n - 1) + fib(n - 2)
  end

  def self.run : Int32
    fib(42)
  end
end

puts Calls.run
