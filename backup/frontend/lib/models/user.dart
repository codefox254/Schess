class User {
  final int id;
  final String email;
  final String username;
  final int rating;
  final int puzzleRating;
  final int streak;
  final DateTime createdAt;
  final UserProfile? profile;

  User({
    required this.id,
    required this.email,
    required this.username,
    required this.rating,
    required this.puzzleRating,
    required this.streak,
    required this.createdAt,
    this.profile,
  });

  factory User.fromJson(Map<String, dynamic> json) {
    return User(
      id: json['id'] as int,
      email: json['email'] as String,
      username: json['username'] as String,
      rating: json['rating'] as int? ?? 1200,
      puzzleRating: json['puzzle_rating'] as int? ?? 1200,
      streak: json['streak'] as int? ?? 0,
      createdAt: DateTime.parse(json['created_at'] as String),
      profile: json['profile'] != null
          ? UserProfile.fromJson(json['profile'])
          : null,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'email': email,
      'username': username,
      'rating': rating,
      'puzzle_rating': puzzleRating,
      'streak': streak,
      'created_at': createdAt.toIso8601String(),
      'profile': profile?.toJson(),
    };
  }
}

class UserProfile {
  final String? firstName;
  final String? lastName;
  final String? country;
  final String? avatarUrl;

  UserProfile({this.firstName, this.lastName, this.country, this.avatarUrl});

  factory UserProfile.fromJson(Map<String, dynamic> json) {
    return UserProfile(
      firstName: json['first_name'] as String?,
      lastName: json['last_name'] as String?,
      country: json['country'] as String?,
      avatarUrl: json['avatar_url'] as String?,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'first_name': firstName,
      'last_name': lastName,
      'country': country,
      'avatar_url': avatarUrl,
    };
  }
}
