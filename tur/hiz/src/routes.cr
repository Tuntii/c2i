# The radix shard, the router under Kemal: 200 routes, a million lookups.
require "radix"

module Routes
  def self.run : String
    tree = Radix::Tree(Int32).new
    100.times do |i|
      tree.add("/area#{i}/users/:id", i)
      tree.add("/area#{i}/files/*path", 1000 + i)
    end
    found = 0
    sum = 0
    500_000.times do |i|
      user = tree.find("/area#{i % 100}/users/#{i}")
      if user.found?
        found += 1
        sum += user.payload + user.params["id"].size
      end
      file = tree.find("/area#{i % 110}/files/a/b.txt")
      if file.found?
        found += 1
        sum += file.payload
      end
    end
    "#{found} #{sum}"
  end
end

puts Routes.run
