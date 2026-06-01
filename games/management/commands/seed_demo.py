from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from common.models import Profile
from games.models import DeveloperReply, Feedback, Game, PatchNote, Review


class Command(BaseCommand):
    help = 'Create demo users, games, feedback, and reviews.'

    def handle(self, *args, **options):
        admin, _ = User.objects.get_or_create(username='admin1', defaults={'email': 'admin1@example.com'})
        admin.is_staff = True
        admin.is_superuser = True
        admin.set_password('1234')
        admin.save()
        admin_profile, _ = Profile.objects.get_or_create(user=admin)
        admin_profile.role = Profile.Role.DEVELOPER
        admin_profile.nickname = '관리자'
        admin_profile.save()

        dev, _ = User.objects.get_or_create(username='dev1', defaults={'email': 'dev1@example.com'})
        dev.set_password('1234')
        dev.save()
        dev_profile, _ = Profile.objects.get_or_create(user=dev)
        dev_profile.role = Profile.Role.DEVELOPER
        dev_profile.nickname = '개발자1'
        dev_profile.save()

        player, _ = User.objects.get_or_create(username='player1', defaults={'email': 'player1@example.com'})
        player.set_password('1234')
        player.save()
        player_profile, _ = Profile.objects.get_or_create(user=player)
        player_profile.role = Profile.Role.PLAYER
        player_profile.nickname = '테스터1'
        player_profile.save()

        games = [
            {
                'title': 'Eternal Mortis Demo',
                'description': '소울라이크 전투와 로그라이크 성장을 결합한 액션 게임 데모입니다.',
                'genre': Game.Genre.ACTION,
                'platform': Game.Platform.PC,
                'version': 'v0.1.0',
                'play_url': 'https://itch.io/',
            },
            {
                'title': 'Puzzle Orbit',
                'description': '행성 궤도를 조정해 에너지를 연결하는 퍼즐 게임입니다. 짧은 세션으로 테스트하기 좋습니다.',
                'genre': Game.Genre.PUZZLE,
                'platform': Game.Platform.WEB,
                'version': 'v0.3.2',
                'play_url': 'https://itch.io/',
            },
            {
                'title': 'Tactics Arena Lite',
                'description': '작은 전장에서 유닛 배치와 턴 순서를 실험하는 전략 전투 프로토타입입니다.',
                'genre': Game.Genre.STRATEGY,
                'platform': Game.Platform.PC,
                'version': 'v0.2.0',
                'play_url': 'https://itch.io/',
            },
        ]

        created_games = []
        for item in games:
            game, _ = Game.objects.get_or_create(
                title=item['title'],
                defaults={
                    'developer': dev,
                    'description': item['description'],
                    'genre': item['genre'],
                    'platform': item['platform'],
                    'version': item['version'],
                    'play_url': item['play_url'],
                    'is_public': True,
                },
            )
            created_games.append(game)

        main_game = created_games[0]
        Feedback.objects.get_or_create(
            game=main_game,
            author=player,
            title='보스 2페이즈 공격 판정이 너무 넓습니다',
            defaults={
                'category': Feedback.Category.BALANCE,
                'content': '회피 타이밍을 맞춰도 피격되는 경우가 잦습니다. 판정 범위를 조금 줄이면 좋겠습니다.',
                'severity': Feedback.Severity.HIGH,
                'version': 'v0.1.0',
            },
        )
        Feedback.objects.get_or_create(
            game=main_game,
            author=player,
            title='상점에서 룬 구매 후 골드가 갱신되지 않습니다',
            defaults={
                'category': Feedback.Category.BUG,
                'content': '구매 자체는 되지만 우측 상단 골드 UI가 바로 갱신되지 않습니다.',
                'severity': Feedback.Severity.MEDIUM,
                'version': 'v0.1.0',
                'reproduce_steps': '1. 상점 진입\n2. 룬 구매\n3. 골드 UI 확인',
            },
        )
        Feedback.objects.get_or_create(
            game=created_games[1],
            author=player,
            title='초반 튜토리얼에서 목표가 조금 헷갈립니다',
            defaults={
                'category': Feedback.Category.UIUX,
                'content': '첫 퍼즐에서 어떤 행성을 먼저 움직여야 하는지 안내가 한 번 더 나오면 좋겠습니다.',
                'severity': Feedback.Severity.LOW,
                'version': 'v0.3.2',
            },
        )
        Feedback.objects.get_or_create(
            game=created_games[2],
            author=player,
            title='원거리 유닛이 너무 강한 것 같습니다',
            defaults={
                'category': Feedback.Category.BALANCE,
                'content': '근접 유닛이 접근하기 전에 전투가 끝나는 경우가 많아서 사거리나 피해량 조정이 필요해 보입니다.',
                'severity': Feedback.Severity.MEDIUM,
                'version': 'v0.2.0',
            },
        )

        first_feedback = Feedback.objects.filter(game=main_game).order_by('created_at').first()
        if first_feedback:
            DeveloperReply.objects.get_or_create(
                feedback=first_feedback,
                author=dev,
                content='제보 감사합니다. 다음 빌드에서 피격 판정과 회피 타이밍을 다시 확인해보겠습니다.',
            )


        PatchNote.objects.get_or_create(
            game=main_game,
            version='v0.1.1',
            title='전투 판정 및 상점 UI 개선 예정',
            defaults={
                'author': dev,
                'content': '보스 2페이즈 피격 판정과 상점 골드 UI 갱신 문제를 다음 테스트 빌드에서 수정할 예정입니다. 회피 타이밍과 룬 구매 후 UI 반영을 중점적으로 확인해주세요.',
            },
        )
        PatchNote.objects.get_or_create(
            game=created_games[1],
            version='v0.3.3',
            title='튜토리얼 안내 문구 보강',
            defaults={
                'author': dev,
                'content': '첫 퍼즐에서 목표를 더 쉽게 이해할 수 있도록 안내 문구와 강조 표시를 추가했습니다.',
            },
        )

        Review.objects.get_or_create(game=main_game, author=player, defaults={'rating': 4, 'content': '전투 손맛이 좋고 룬 빌드가 기대됩니다.'})
        Review.objects.get_or_create(game=created_games[1], author=player, defaults={'rating': 5, 'content': '짧게 즐기기 좋고 UI가 깔끔합니다.'})
        Review.objects.get_or_create(game=created_games[2], author=player, defaults={'rating': 3, 'content': '전략성은 좋지만 밸런스 조정이 필요합니다.'})

        self.stdout.write(self.style.SUCCESS('Demo data created. admin1/1234, dev1/1234, player1/1234'))
