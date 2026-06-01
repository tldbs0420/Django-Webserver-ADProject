import random
from datetime import timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from common.models import Profile
from games.models import Comment, DeveloperReply, Feedback, Game, PatchNote, Report, Review


class Command(BaseCommand):
    help = 'Create many random games, users, feedback, reviews, comments, and votes for stress testing.'

    def add_arguments(self, parser):
        parser.add_argument('--developers', type=int, default=15, help='Number of developer accounts to create.')
        parser.add_argument('--players', type=int, default=120, help='Number of player accounts to create.')
        parser.add_argument('--games', type=int, default=60, help='Number of games to create.')
        parser.add_argument('--feedback', type=int, default=900, help='Number of feedback posts to create.')
        parser.add_argument('--reviews', type=int, default=1200, help='Number of reviews to create. Limited by games * players.')
        parser.add_argument('--comments', type=int, default=1200, help='Number of comments to create.')
        parser.add_argument('--developer-replies', type=int, default=250, help='Number of developer reply posts to create.')
        parser.add_argument('--patch-notes', type=int, default=180, help='Number of patch notes to create.')
        parser.add_argument('--reports', type=int, default=180, help='Number of user reports to create for admin review.')
        parser.add_argument('--max-votes', type=int, default=18, help='Maximum random votes per feedback.')
        parser.add_argument('--reset', action='store_true', help='Delete previously generated test/bulk users first. This cascades their games, feedback, reviews, and comments.')

    @transaction.atomic
    def handle(self, *args, **options):
        random.seed(20260601)

        if options['reset']:
            deleted_test, _ = User.objects.filter(username__startswith='test_').delete()
            deleted_bulk, _ = User.objects.filter(username__startswith='bulk_').delete()
            self.stdout.write(self.style.WARNING(f'Reset complete. Deleted {deleted_test + deleted_bulk} test-related objects.'))

        developers = self._create_users(
            prefix='test_dev',
            total=options['developers'],
            role=Profile.Role.DEVELOPER,
            nickname_prefix='테스트개발자',
        )
        players = self._create_users(
            prefix='test_player',
            total=options['players'],
            role=Profile.Role.PLAYER,
            nickname_prefix='테스트유저',
        )

        games = self._create_games(developers, options['games'])
        feedbacks = self._create_feedbacks(games, players, options['feedback'])
        reviews = self._create_reviews(games, players, options['reviews'])
        comments = self._create_comments(feedbacks, players, options['comments'])
        developer_replies = self._create_developer_replies(feedbacks, options['developer_replies'])
        patch_notes = self._create_patch_notes(games, options['patch_notes'])
        self._create_votes(feedbacks, players, options['max_votes'])
        reports = self._create_reports(feedbacks, reviews, comments, players, options['reports'])

        self.stdout.write(self.style.SUCCESS('Bulk seed data created.'))
        self.stdout.write(f'  developers: {len(developers)}')
        self.stdout.write(f'  players   : {len(players)}')
        self.stdout.write(f'  games     : {len(games)}')
        self.stdout.write(f'  feedback  : {len(feedbacks)}')
        self.stdout.write(f'  reviews   : {reviews}')
        self.stdout.write(f'  comments  : {comments}')
        self.stdout.write(f'  dev replies: {developer_replies}')
        self.stdout.write(f'  patch notes: {patch_notes}')
        self.stdout.write(f'  reports   : {reports}')
        self.stdout.write('Sample accounts: test_dev_001 / 1234, test_player_001 / 1234')

    def _create_users(self, *, prefix, total, role, nickname_prefix):
        users = []
        for i in range(1, total + 1):
            username = f'{prefix}_{i:03d}'
            user, _ = User.objects.get_or_create(
                username=username,
                defaults={'email': f'{username}@example.com'},
            )
            user.email = f'{username}@example.com'
            user.set_password('1234')
            user.save()

            profile, _ = Profile.objects.get_or_create(user=user)
            profile.role = role
            profile.nickname = f'{nickname_prefix}{i:03d}'
            profile.save()
            users.append(user)
        return users

    def _create_games(self, developers, total):
        genre_values = [value for value, _ in Game.Genre.choices]
        platform_values = [value for value, _ in Game.Platform.choices]
        title_words_a = ['Shadow', 'Neon', 'Pixel', 'Abyss', 'Rune', 'Orbit', 'Blade', 'Echo', 'Nova', 'Dust']
        title_words_b = ['Runner', 'Quest', 'Arena', 'Tactics', 'Dungeon', 'Signal', 'Frontier', 'Garden', 'Labyrinth', 'Chronicle']
        descriptions = [
            '짧은 플레이 세션에서 핵심 전투와 성장 구조를 테스트하는 프로토타입입니다.',
            '플레이어의 조작감, 튜토리얼 이해도, UI 가독성 피드백을 받기 위한 데모입니다.',
            '밸런스와 스테이지 흐름을 빠르게 검증하기 위한 인디 게임 테스트 빌드입니다.',
            '초반 몰입감과 반복 플레이 동기를 확인하기 위해 공개된 플레이테스트 버전입니다.',
        ]
        games = []
        for i in range(1, total + 1):
            title = f'{random.choice(title_words_a)} {random.choice(title_words_b)} {i:03d}'
            game, created = Game.objects.get_or_create(
                title=title,
                defaults={
                    'developer': random.choice(developers),
                    'description': random.choice(descriptions),
                    'genre': random.choice(genre_values),
                    'platform': random.choice(platform_values),
                    'version': f'v0.{random.randint(1, 9)}.{random.randint(0, 9)}',
                    'play_url': 'https://itch.io/',
                    'is_public': random.random() > 0.08,
                },
            )
            if created:
                created_at = timezone.now() - timedelta(days=random.randint(0, 120), hours=random.randint(0, 23))
                Game.objects.filter(pk=game.pk).update(created_at=created_at, updated_at=created_at)
            games.append(game)
        return games

    def _create_feedbacks(self, games, players, total):
        category_values = [value for value, _ in Feedback.Category.choices]
        severity_values = [value for value, _ in Feedback.Severity.choices]
        status_values = [value for value, _ in Feedback.Status.choices]
        title_pool = {
            Feedback.Category.BUG: [
                '특정 상황에서 UI가 갱신되지 않습니다',
                '스테이지 전환 후 캐릭터가 멈춥니다',
                '상호작용 버튼이 간헐적으로 먹히지 않습니다',
                '보상 획득 후 수치가 바로 반영되지 않습니다',
            ],
            Feedback.Category.BALANCE: [
                '초반 난이도가 조금 급격하게 상승합니다',
                '원거리 적의 피해량이 너무 높습니다',
                '회복 아이템 드랍률 조정이 필요합니다',
                '보스 2페이즈 패턴 간격이 짧습니다',
            ],
            Feedback.Category.STORY: [
                '도입부 목표 설명이 조금 부족합니다',
                'NPC 대사가 세계관을 더 보여주면 좋겠습니다',
                '엔딩 조건을 추측하기 어렵습니다',
            ],
            Feedback.Category.UIUX: [
                '필터 버튼의 선택 상태가 더 뚜렷하면 좋겠습니다',
                '튜토리얼 안내 문구가 너무 빨리 사라집니다',
                '아이템 설명창의 글씨가 작습니다',
            ],
            Feedback.Category.CONTROL: [
                '회피 입력 반응이 조금 늦게 느껴집니다',
                '패드 조작 시 메뉴 이동이 어색합니다',
                '카메라 회전 감도가 기본값에서 빠릅니다',
            ],
            Feedback.Category.ETC: [
                '전체적으로 완성도가 기대됩니다',
                '사운드 피드백이 더 강하면 좋겠습니다',
            ],
        }
        content_pool = [
            '여러 번 플레이하면서 같은 현상을 확인했습니다. 개발자가 처리 상태를 바꿔가며 관리하기 좋은 유형의 피드백입니다.',
            '재현 빈도는 높지 않지만 플레이 흐름을 끊는 문제가 있어 확인이 필요해 보입니다.',
            '게임의 핵심 재미는 좋지만, 특정 구간에서 UX가 조금 불편하게 느껴졌습니다.',
            '다른 플레이어도 비슷하게 느낄 수 있을 것 같아 공감 기능으로 우선순위를 확인하면 좋겠습니다.',
        ]
        feedbacks = []
        for i in range(1, total + 1):
            game = random.choice(games)
            author = random.choice(players)
            category = random.choice(category_values)
            title = f'{random.choice(title_pool.get(category, title_pool[Feedback.Category.ETC]))} #{i:04d}'
            defaults = {
                'category': category,
                'content': random.choice(content_pool),
                'severity': random.choice(severity_values),
                'status': random.choice(status_values),
                'version': game.version,
                'reproduce_steps': '',
            }
            if category == Feedback.Category.BUG:
                defaults['reproduce_steps'] = '1. 게임 실행\n2. 해당 스테이지 진입\n3. 상호작용 또는 전투 진행\n4. 증상 확인'
            feedback, created = Feedback.objects.get_or_create(
                game=game,
                author=author,
                title=title,
                defaults=defaults,
            )
            if created:
                created_at = timezone.now() - timedelta(days=random.randint(0, 90), minutes=random.randint(0, 1440))
                Feedback.objects.filter(pk=feedback.pk).update(created_at=created_at, updated_at=created_at)
            feedbacks.append(feedback)
        return feedbacks

    def _create_reviews(self, games, players, total):
        max_reviews = len(games) * len(players)
        target = min(total, max_reviews)
        contents = [
            '짧게 테스트하기 좋고 핵심 재미가 잘 보입니다.',
            '아이디어는 좋은데 UI 안내가 조금 더 필요합니다.',
            '밸런스 조정만 되면 완성도가 꽤 좋아질 것 같습니다.',
            '조작감과 피드백이 좋아서 다음 빌드가 기대됩니다.',
            '초반 진입 장벽은 있지만 익숙해지면 재미있습니다.',
        ]
        pairs = set()
        while len(pairs) < target:
            pairs.add((random.choice(games).id, random.choice(players).id))
        for index, (game_id, player_id) in enumerate(pairs, start=1):
            review, created = Review.objects.update_or_create(
                game_id=game_id,
                author_id=player_id,
                defaults={'rating': random.randint(1, 5), 'content': random.choice(contents)},
            )
            if created:
                created_at = timezone.now() - timedelta(days=random.randint(0, 80), minutes=random.randint(0, 1440))
                Review.objects.filter(pk=review.pk).update(created_at=created_at, updated_at=created_at)
        return target

    def _create_comments(self, feedbacks, players, total):
        if not feedbacks:
            return 0
        comment_texts = [
            '저도 비슷한 상황을 겪었습니다.',
            '다음 빌드에서 다시 확인해보겠습니다.',
            '재현 조건을 조금 더 확인해볼 필요가 있어 보입니다.',
            '개선되면 플레이 흐름이 훨씬 좋아질 것 같습니다.',
            '상세한 제보 감사합니다.',
        ]
        created_count = 0
        for i in range(1, total + 1):
            feedback = random.choice(feedbacks)
            author = random.choice(players)
            content = random.choice(comment_texts)
            comment = Comment.objects.create(
                feedback=feedback,
                author=author,
                content=content,
            )
            created_count += 1
            created_at = timezone.now() - timedelta(days=random.randint(0, 60), minutes=random.randint(0, 1440))
            Comment.objects.filter(pk=comment.pk).update(created_at=created_at, updated_at=created_at)
        return created_count


    def _create_developer_replies(self, feedbacks, total):
        if not feedbacks:
            return 0
        reply_texts = [
            '제보 감사합니다. 내부에서 재현 여부를 확인한 뒤 다음 빌드에 반영하겠습니다.',
            '말씀해주신 부분은 이미 수정 예정 목록에 추가했습니다. 패치 후 다시 확인 부탁드립니다.',
            '스크린샷이나 영상이 있다면 추가로 확인하겠습니다. 우선 현재 빌드에서 로그를 점검하겠습니다.',
            '밸런스 영향이 큰 항목이라 수치 조정 후 테스트 빌드에 반영하겠습니다.',
            '의견 감사합니다. 같은 피드백이 여러 번 들어오고 있어 우선순위를 높여두겠습니다.',
        ]
        created_count = 0
        for i in range(1, total + 1):
            feedback = random.choice(feedbacks)
            content = random.choice(reply_texts)
            reply = DeveloperReply.objects.create(
                feedback=feedback,
                author=feedback.game.developer,
                content=content,
            )
            created_count += 1
            created_at = timezone.now() - timedelta(days=random.randint(0, 50), minutes=random.randint(0, 1440))
            DeveloperReply.objects.filter(pk=reply.pk).update(created_at=created_at, updated_at=created_at)
        return created_count


    def _create_patch_notes(self, games, total):
        if not games:
            return 0
        titles = [
            '피드백 반영 업데이트 안내',
            '밸런스 조정 및 버그 수정',
            'UI/UX 개선 패치',
            '플레이테스트 빌드 업데이트',
            '알려진 문제와 수정 예정 사항',
        ]
        contents = [
            '이번 빌드에서는 플레이어 피드백을 바탕으로 조작감과 UI 안내를 일부 개선했습니다. 다음 테스트에서는 초반 흐름과 튜토리얼 이해도를 중점적으로 확인해주세요.',
            '주요 버그 제보를 확인하여 스테이지 전환, 보상 수치 갱신, 일부 상호작용 문제를 수정했습니다. 재현 여부를 다시 확인해주시면 좋겠습니다.',
            '밸런스 피드백을 반영하여 적 피해량과 아이템 드랍률을 조정했습니다. 과도하게 쉬워지거나 어려워진 구간이 있는지 확인하고 있습니다.',
            '리뷰와 피드백을 바탕으로 화면 가독성과 필터 UI를 개선했습니다. 아직 일부 알려진 문제가 있어 다음 빌드에서 추가 수정할 예정입니다.',
        ]
        created_count = 0
        for i in range(1, total + 1):
            game = random.choice(games)
            note = PatchNote.objects.create(
                game=game,
                author=game.developer,
                version=f'v0.{random.randint(1, 9)}.{random.randint(0, 9)}',
                title=random.choice(titles),
                content=random.choice(contents),
            )
            created_count += 1
            created_at = timezone.now() - timedelta(days=random.randint(0, 45), minutes=random.randint(0, 1440))
            PatchNote.objects.filter(pk=note.pk).update(created_at=created_at, updated_at=created_at)
        return created_count


    def _create_reports(self, feedbacks, review_count, comment_count, players, total):
        # review_count is a count returned by _create_reviews, so query actual objects here.
        reviews = list(Review.objects.select_related('author', 'game').filter(author__username__startswith='test_player'))
        comments = list(Comment.objects.select_related('author', 'feedback').filter(author__username__startswith='test_player'))
        feedback_pool = list(feedbacks)
        pools = [
            (Report.TargetType.FEEDBACK, feedback_pool),
            (Report.TargetType.REVIEW, reviews),
            (Report.TargetType.COMMENT, comments),
        ]
        reasons = [
            '내용이 게임과 관련이 없어 보입니다.',
            '욕설 또는 공격적인 표현이 포함되어 있습니다.',
            '동일한 내용을 반복해서 올린 스팸으로 보입니다.',
            '부정확한 정보가 포함되어 관리자 확인이 필요합니다.',
        ]
        created_count = 0
        attempts = 0
        while created_count < total and attempts < total * 10:
            attempts += 1
            target_type, pool = random.choice(pools)
            if not pool or not players:
                continue
            target = random.choice(pool)
            reporter = random.choice(players)
            if getattr(target, 'author_id', None) == reporter.id:
                continue
            kwargs = {'feedback': None, 'review': None, 'comment': None}
            if target_type == Report.TargetType.FEEDBACK:
                kwargs['feedback'] = target
                exists = Report.objects.filter(reporter=reporter, target_type=target_type, feedback=target, is_resolved=False).exists()
            elif target_type == Report.TargetType.REVIEW:
                kwargs['review'] = target
                exists = Report.objects.filter(reporter=reporter, target_type=target_type, review=target, is_resolved=False).exists()
            else:
                kwargs['comment'] = target
                exists = Report.objects.filter(reporter=reporter, target_type=target_type, comment=target, is_resolved=False).exists()
            if exists:
                continue
            Report.objects.create(
                reporter=reporter,
                target_type=target_type,
                reason=random.choice(reasons),
                is_resolved=random.random() < 0.25,
                **kwargs,
            )
            created_count += 1
        return created_count

    def _create_votes(self, feedbacks, players, max_votes):
        if not players:
            return
        for feedback in feedbacks:
            vote_count = random.randint(0, min(max_votes, len(players)))
            if vote_count:
                feedback.voters.add(*random.sample(players, vote_count))
