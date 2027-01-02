module Greeter
  class NoName < Exception
  end

  def self.greet(names : Array(String)) : String
    raise NoName.new("nobody to greet") if names.empty?
    names.sort!
    "Hello, #{names.join(" and ")}"
  end

  def self.polite(names : Array(String)) : String
    greet(names)
  rescue ex : NoName
    "Hello, stranger"
  end

  class Door
    getter steps = [] of String

    def close : Nil
      @steps << "close"
    end

    def close! : Nil
      @steps << "lock"
      close
    end
  end
end
