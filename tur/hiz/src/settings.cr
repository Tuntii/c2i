# The toml shard: reads the same 400 tables 150 times. The shard raises and rescues an error for
# three keys of each table, and that takes most of the time in both languages.
require "toml"

module Settings
  def self.run : String
    text = String.build do |io|
      400.times do |i|
        io << "[server" << i << "]\n"
        io << "name = \"node " << i << "\"\n"
        io << "port = " << 8000 + i << "\n"
        io << "ratio = 0.5\n"
        io << "tags = [\"a\", \"b\", \"c\"]\n\n"
      end
    end
    sum = 0_i64
    150.times do
      table = TOML.parse(text)
      400.times { |i| sum += table["server#{i}"]["port"].as_i }
    end
    "#{text.bytesize} #{sum}"
  end
end

puts Settings.run
