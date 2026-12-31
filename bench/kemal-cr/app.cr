require "kemal"

logging false

get "/" { "Merhaba" }
get "/users/:id" { |env| "user #{env.params.url["id"]}" }
get "/json" do |env|
  env.response.content_type = "application/json"
  {name: "iyi", ok: true, sayi: 42}.to_json
end

Kemal.config.env = "production"
Kemal.run(4001)
