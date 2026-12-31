# Array reads and writes: primes below twenty million.
module Arrays
  def self.run : Int32
    limit = 20_000_000
    prime = Array(Bool).new(limit + 1, true)
    count = 0
    i = 2
    while i <= limit
      if prime[i]
        count += 1
        j = i + i
        while j <= limit
          prime[j] = false
          j += i
        end
      end
      i += 1
    end
    count
  end
end

puts Arrays.run
