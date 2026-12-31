# Strings and a hash: builds four million words and counts them.
module Words
  def self.run : String
    counts = Hash(String, Int32).new(0)
    seed = 42
    4_000_000.times do
      seed = (seed * 3877 + 29573) % 139968
      word = "w#{seed % 50000}"
      counts[word] += 1
    end
    most = 0
    counts.each { |_, count| most = count if count > most }
    "#{counts.size} #{most}"
  end
end

puts Words.run
