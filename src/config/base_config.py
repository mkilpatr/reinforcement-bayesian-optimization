from argparse import ArgumentParser

from pydantic_settings import BaseSettings
from pydantic import Field

import types
from typing import get_origin, get_args, Union, Optional


class BaseConfig(BaseSettings):
    """
    BaseConfig is the base configuration class for training and inference.
    """

    config_file: Optional[str] = Field(default=None, description="Path to configuration file.")

    @classmethod
    def parse_args(cls):
        parser = ArgumentParser()
        for name, field in cls.model_fields.items():
            field_type = field.annotation
            if get_origin(field_type) in (Union, types.UnionType):
                type_args = get_args(field_type)
                non_none_args = tuple(arg for arg in type_args if arg is not type(None))
                if len(non_none_args) == 1:
                    field_type = non_none_args[0]
            assert field_type
            if field_type is bool:
                parser.add_argument(
                    f"--{name}",
                    action="store_true",
                    default=field.default,
                    help=field.description,
                )
            else:
                parser.add_argument(
                    f"--{name}",
                    type=field_type,
                    default=field.default,
                    help=field.description,
                )
        args = parser.parse_args()

        if not args.config_file:
            config = cls()
        else:
            print(f'Using config: {args.config_file}')
            with open(args.config_file, 'rt') as f:
                config = cls.model_validate_json(f.read())

        settings = config.model_dump()
        for key, value in vars(args).items():
            if value != cls.model_fields[key].default:
                settings[key] = value

        return cls(**settings)

    model_config = {
        "arbitrary_types_allowed": True,
        "extra": "allow",
        "env_file": ".env",
    }
